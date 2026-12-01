"""Unit tests for Lab 2: OpenAI API Integration & Conversational Memory."""

from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest
from openai import AuthenticationError, RateLimitError

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from chat_assistant import AssistantAPIError, ChatConfig, OpenAIChatAssistant
from config import ConfigurationError, OpenAISettings, load_openai_settings


class _FakeCompletions:
    def __init__(self, mode: str = "ok") -> None:
        self.mode = mode
        self.calls: list[dict] = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        if self.mode == "auth_error":
            req = httpx.Request("POST", "https://api.openai.com/v1/chat/completions")
            resp = httpx.Response(401, request=req)
            raise AuthenticationError("Invalid key", response=resp, body=None)
        if self.mode == "rate_limit":
            req = httpx.Request("POST", "https://api.openai.com/v1/chat/completions")
            resp = httpx.Response(429, request=req)
            raise RateLimitError("Rate limit", response=resp, body=None)

        last_user = kwargs["messages"][-1]["content"]
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=f"Echo: {last_user}"))]
        )


class _FakeClient:
    def __init__(self, mode: str = "ok") -> None:
        self.completions = _FakeCompletions(mode=mode)
        self.chat = SimpleNamespace(completions=self.completions)


def test_load_openai_settings_missing_key_raises(monkeypatch, tmp_path) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    empty_env = tmp_path / ".env"
    empty_env.write_text("", encoding="utf-8")

    with pytest.raises(ConfigurationError, match="OPENAI_API_KEY"):
        load_openai_settings(env_file=empty_env)


def test_load_openai_settings_from_env_file(monkeypatch, tmp_path) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_MODEL", raising=False)
    monkeypatch.delenv("OPENAI_BASE_URL", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text(
        "OPENAI_API_KEY=sk-test-123\nOPENAI_MODEL=gpt-4o-mini\n",
        encoding="utf-8",
    )

    settings = load_openai_settings(env_file=env_file)
    assert settings.api_key == "sk-test-123"
    assert settings.model == "gpt-4o-mini"
    assert settings.source == "environment"


def test_single_turn_does_not_mutate_memory() -> None:
    fake = _FakeClient()
    assistant = OpenAIChatAssistant(
        settings=OpenAISettings(api_key="sk-test"),
        client=fake,
    )

    reply = assistant.ask_once("Explain tokens.")
    assert reply == "Echo: Explain tokens."
    assert assistant.memory == []
    assert len(fake.completions.calls[0]["messages"]) == 2


def test_multi_turn_memory_and_window_trimming() -> None:
    fake = _FakeClient()
    assistant = OpenAIChatAssistant(
        settings=OpenAISettings(api_key="sk-test"),
        chat_config=ChatConfig(max_history_turns=2),
        client=fake,
    )

    assistant.chat("Turn 1")
    assistant.chat("Turn 2")
    assistant.chat("Turn 3")

    # max_history_turns=2 -> keeps 4 messages (2 user + 2 assistant)
    assert len(assistant.memory) == 4
    assert assistant.memory[0]["content"] == "Turn 2"
    assert assistant.memory[-1]["content"] == "Echo: Turn 3"

    assistant.clear_memory()
    assert assistant.memory == []


def test_exception_handling_and_memory_rollback() -> None:
    assistant = OpenAIChatAssistant(
        settings=OpenAISettings(api_key="bad"),
        client=_FakeClient(mode="auth_error"),
    )

    with pytest.raises(AssistantAPIError, match="Authentication failed"):
        assistant.chat("Hello")
    assert assistant.memory == []

    rate_limited = OpenAIChatAssistant(
        settings=OpenAISettings(api_key="ok"),
        client=_FakeClient(mode="rate_limit"),
    )
    with pytest.raises(AssistantAPIError, match="Rate limit"):
        rate_limited.ask_once("Hello")


def test_empty_prompt_raises_value_error() -> None:
    assistant = OpenAIChatAssistant(
        settings=OpenAISettings(api_key="sk-test"),
        client=_FakeClient(),
    )
    with pytest.raises(ValueError, match="empty"):
        assistant.ask_once("   ")
    with pytest.raises(ValueError, match="empty"):
        assistant.chat("")


def test_lab2_web_server_routes(monkeypatch) -> None:
    import importlib.util
    from fastapi.testclient import TestClient

    lab2_dir = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(lab2_dir))
    spec = importlib.util.spec_from_file_location("lab2_server", lab2_dir / "server.py")
    assert spec and spec.loader
    lab2_server = importlib.util.module_from_spec(spec)
    sys.modules["lab2_server"] = lab2_server
    spec.loader.exec_module(lab2_server)

    fake = _FakeClient()
    monkeypatch.setattr(
        lab2_server,
        "_load_settings",
        lambda: OpenAISettings(api_key="sk-test", model="gpt-4o-mini"),
    )

    client = TestClient(lab2_server.app)
    home = client.get("/")
    assert home.status_code == 200
    assert "PulseChat" in home.text

    sess = client.post("/api/session", json={"temperature": 0.5, "max_history_turns": 4}).json()
    sid = sess["session_id"]
    lab2_server._SESSIONS[sid]._client = fake

    single = client.post("/api/chat", json={"session_id": sid, "message": "Hi", "mode": "single"})
    assert single.status_code == 200
    assert single.json()["memory"] == []

    multi = client.post("/api/chat", json={"session_id": sid, "message": "Remember me", "mode": "multi"})
    assert multi.status_code == 200
    assert len(multi.json()["memory"]) == 2

    cleared = client.post("/api/clear", json={"session_id": sid})
    assert cleared.status_code == 200
    assert cleared.json()["memory"] == []
