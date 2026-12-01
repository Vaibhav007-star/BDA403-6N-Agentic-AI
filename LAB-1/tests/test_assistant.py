"""Unit tests for Lab 1: Custom GPT Assistant."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from assistant import AssistantConfig, CustomGPTAssistant
from personas import PRESET_PERSONAS, PersonaConfig, build_system_prompt


def test_build_system_prompt_contains_all_sections() -> None:
    persona = PRESET_PERSONAS["socratic_tutor"]
    prompt = build_system_prompt(persona)

    assert persona.name in prompt
    assert persona.role in prompt
    assert "## Objectives" in prompt
    assert "## Tone & Style" in prompt
    assert "## Target Audience" in prompt
    assert "## Core Instructions" in prompt
    assert "## Constraints & Guardrails" in prompt
    assert "## Output Format" in prompt
    for objective in persona.objectives:
        assert objective in prompt
    for instruction in persona.instructions:
        assert instruction in prompt
    for constraint in persona.constraints:
        assert constraint in prompt


def test_demo_chat_updates_history_and_resets() -> None:
    assistant = CustomGPTAssistant(
        persona=PRESET_PERSONAS["code_reviewer"],
        config=AssistantConfig(provider="demo"),
    )

    reply = assistant.chat("Review my sorting function.")
    assert "Atlas" in reply
    assert len(assistant.history) == 2
    assert assistant.history[0]["role"] == "user"
    assert assistant.history[1]["role"] == "assistant"

    assistant.reset()
    assert assistant.history == []


def test_empty_message_raises_value_error() -> None:
    assistant = CustomGPTAssistant(config=AssistantConfig(provider="demo"))
    with pytest.raises(ValueError, match="cannot be empty"):
        assistant.chat("   ")


def test_switching_persona_updates_prompt_and_clears_history() -> None:
    assistant = CustomGPTAssistant(
        persona=PRESET_PERSONAS["socratic_tutor"],
        config=AssistantConfig(provider="demo"),
    )
    assistant.chat("Hello")
    assert len(assistant.history) == 2

    assistant.set_persona(PRESET_PERSONAS["interview_coach"], reset_history=True)
    assert assistant.persona.id == "interview_coach"
    assert assistant.history == []
    assert "Nova" in assistant.system_prompt


def test_custom_persona_and_markdown_export() -> None:
    custom = PersonaConfig(
        id="custom_chef",
        name="Chef Byte",
        role="concise culinary assistant",
        tone="Warm and practical.",
        target_audience="Busy home cooks.",
        instructions=["Suggest 5-ingredient recipes."],
        constraints=["Always list allergens."],
        output_format="Ingredients list followed by numbered steps.",
    )
    assistant = CustomGPTAssistant(
        persona=custom,
        config=AssistantConfig(provider="demo"),
    )
    assistant.chat("Quick dinner idea?")
    transcript = assistant.export_transcript()

    assert "# Chat Transcript — Chef Byte" in transcript
    assert "Suggest 5-ingredient recipes." in transcript
    assert "Quick dinner idea?" in transcript


def test_web_api_session_chat_and_export() -> None:
    import importlib.util
    from fastapi.testclient import TestClient

    lab1_dir = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(lab1_dir))
    spec = importlib.util.spec_from_file_location("lab1_server", lab1_dir / "server.py")
    assert spec and spec.loader
    lab1_server = importlib.util.module_from_spec(spec)
    sys.modules["lab1_server"] = lab1_server
    spec.loader.exec_module(lab1_server)

    client = TestClient(lab1_server.app)

    home = client.get("/")
    assert home.status_code == 200
    assert "Atelier GPT" in home.text

    presets_resp = client.get("/api/personas")
    assert presets_resp.status_code == 200
    assert len(presets_resp.json()["personas"]) >= 3

    sess = client.post(
        "/api/session",
        json={"persona_id": "socratic_tutor", "provider": "demo", "temperature": 0.5},
    ).json()
    sid = sess["session_id"]

    chat = client.post("/api/chat", json={"session_id": sid, "message": "What is attention?"})
    assert chat.status_code == 200
    assert "Prof. Ada" in chat.json()["reply"]

    exported = client.get(f"/api/export/{sid}")
    assert exported.status_code == 200
    assert "What is attention?" in exported.text
