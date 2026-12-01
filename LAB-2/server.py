"""FastAPI web server for Lab 2: OpenAI Chat Completions & Memory Studio."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Literal, Optional
import uuid

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from chat_assistant import AssistantAPIError, ChatConfig, OpenAIChatAssistant
from config import ConfigurationError, OpenAISettings, load_openai_settings

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="Lab 2 — OpenAI Chat Completions Studio")
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

_SESSIONS: Dict[str, OpenAIChatAssistant] = {}


def _load_settings() -> OpenAISettings:
    """Load credentials from LAB-2/.env, falling back to LAB-1/.env if present."""
    lab2_env = BASE_DIR / ".env"
    lab1_env = BASE_DIR.parent / "LAB-1" / ".env"
    target = lab2_env if lab2_env.exists() else lab1_env
    return load_openai_settings(env_file=target)


class SessionRequest(BaseModel):
    session_id: Optional[str] = None
    temperature: float = Field(default=0.7, ge=0.0, le=1.5)
    max_tokens: int = Field(default=700, ge=100, le=2000)
    max_history_turns: int = Field(default=6, ge=1, le=20)
    system_prompt: Optional[str] = None


class ChatRequest(BaseModel):
    session_id: str
    message: str
    mode: Literal["single", "multi"] = "multi"


class ResetRequest(BaseModel):
    session_id: str


@app.get("/")
def serve_index() -> FileResponse:
    """Serve the Lab 2 single-page web app."""
    return FileResponse(str(STATIC_DIR / "index.html"))


@app.post("/api/session")
def init_or_update_session(req: SessionRequest) -> Dict[str, object]:
    """Create or update a Lab 2 assistant session."""
    sid = req.session_id or str(uuid.uuid4())
    try:
        settings = _load_settings()
    except ConfigurationError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    cfg = ChatConfig(
        temperature=req.temperature,
        max_tokens=req.max_tokens,
        max_history_turns=req.max_history_turns,
    )
    if req.system_prompt and req.system_prompt.strip():
        cfg.system_prompt = req.system_prompt.strip()

    if sid in _SESSIONS:
        assistant = _SESSIONS[sid]
        assistant.settings = settings
        assistant.config = cfg
    else:
        assistant = OpenAIChatAssistant(settings=settings, chat_config=cfg)
        _SESSIONS[sid] = assistant

    return {
        "session_id": sid,
        "model": settings.model,
        "source": settings.source,
        "memory": assistant.memory,
        "max_history_turns": assistant.config.max_history_turns,
    }


@app.post("/api/chat")
def run_chat(req: ChatRequest) -> Dict[str, object]:
    """Execute either a single-turn (stateless) or multi-turn (memory) request."""
    assistant = _SESSIONS.get(req.session_id)
    if assistant is None:
        raise HTTPException(status_code=404, detail="Session not found. Refresh page.")

    try:
        if req.mode == "single":
            reply = assistant.ask_once(req.message)
        else:
            reply = assistant.chat(req.message)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except AssistantAPIError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    return {
        "reply": reply,
        "mode": req.mode,
        "memory": assistant.memory,
    }


@app.post("/api/clear")
def clear_memory(req: ResetRequest) -> Dict[str, object]:
    """Clear conversational memory for the session."""
    assistant = _SESSIONS.get(req.session_id)
    if assistant is None:
        raise HTTPException(status_code=404, detail="Session not found.")
    assistant.clear_memory()
    return {"status": "ok", "memory": []}


@app.post("/api/test-exception")
def test_exception_handling(req: ResetRequest) -> Dict[str, object]:
    """Demonstrate graceful exception handling & memory rollback with an invalid key."""
    assistant = _SESSIONS.get(req.session_id)
    if assistant is None:
        raise HTTPException(status_code=404, detail="Session not found.")

    assert assistant.settings is not None
    bad_assistant = OpenAIChatAssistant(
        settings=OpenAISettings(
            api_key="invalid-demo-key",
            model=assistant.settings.model,
            base_url=assistant.settings.base_url,
        )
    )
    try:
        bad_assistant.chat("Test error handling")
    except AssistantAPIError as exc:
        return {
            "caught_exception": "AssistantAPIError",
            "message": str(exc),
            "rolled_back_memory_count": len(bad_assistant.memory),
        }
    return {"caught_exception": None, "message": "Unexpectedly succeeded."}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("server:app", host="127.0.0.1", port=8502, reload=False)
