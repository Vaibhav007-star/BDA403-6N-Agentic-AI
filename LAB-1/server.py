"""FastAPI web server for Lab 1: Custom GPT Assistant website."""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Dict, List, Literal, Optional
import uuid

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from assistant import AssistantConfig, CustomGPTAssistant
from personas import PRESET_PERSONAS, PersonaConfig, build_system_prompt

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="Lab 1 — Custom GPT Assistant Studio")
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# In-memory session store keyed by session_id
_SESSIONS: Dict[str, CustomGPTAssistant] = {}


class CustomPersonaPayload(BaseModel):
    name: str = Field(..., min_length=1)
    role: str = Field(..., min_length=1)
    tone: str = "Clear and helpful."
    target_audience: str = "General learners."
    objectives: List[str] = Field(default_factory=list)
    instructions: List[str] = Field(default_factory=list)
    constraints: List[str] = Field(default_factory=list)
    output_format: str = "Structured paragraphs with bullet points."
    conversation_starters: List[str] = Field(default_factory=list)


class SessionConfigRequest(BaseModel):
    session_id: Optional[str] = None
    persona_id: str = "socratic_tutor"
    custom_persona: Optional[CustomPersonaPayload] = None
    provider: Literal["auto", "openai", "gemini", "demo"] = "auto"
    temperature: float = Field(default=0.7, ge=0.0, le=1.5)


class ChatRequest(BaseModel):
    session_id: str
    message: str


class ResetRequest(BaseModel):
    session_id: str


def _resolve_persona(
    persona_id: str, custom_payload: Optional[CustomPersonaPayload]
) -> PersonaConfig:
    if persona_id == "custom":
        if custom_payload is None:
            raise HTTPException(status_code=400, detail="custom_persona payload is required.")
        return PersonaConfig(
            id="custom",
            name=custom_payload.name.strip(),
            role=custom_payload.role.strip(),
            tone=custom_payload.tone.strip(),
            target_audience=custom_payload.target_audience.strip(),
            objectives=[x.strip() for x in custom_payload.objectives if x.strip()],
            instructions=[x.strip() for x in custom_payload.instructions if x.strip()],
            constraints=[x.strip() for x in custom_payload.constraints if x.strip()],
            output_format=custom_payload.output_format.strip(),
            conversation_starters=[
                x.strip() for x in custom_payload.conversation_starters if x.strip()
            ],
        )
    if persona_id not in PRESET_PERSONAS:
        raise HTTPException(status_code=404, detail=f"Unknown persona_id: {persona_id}")
    return PRESET_PERSONAS[persona_id]


@app.get("/")
def serve_index() -> FileResponse:
    """Serve the main single-page web interface."""
    return FileResponse(str(STATIC_DIR / "index.html"))


@app.get("/api/personas")
def list_personas() -> Dict[str, object]:
    """Return all preset personas with their compiled system prompts."""
    presets = []
    for persona in PRESET_PERSONAS.values():
        item = asdict(persona)
        item["system_prompt"] = build_system_prompt(persona)
        presets.append(item)
    return {"personas": presets}


@app.post("/api/session")
def init_or_update_session(req: SessionConfigRequest) -> Dict[str, object]:
    """Create or update a chat session with the chosen persona and settings."""
    sid = req.session_id or str(uuid.uuid4())
    persona = _resolve_persona(req.persona_id, req.custom_persona)
    config = AssistantConfig(provider=req.provider, temperature=req.temperature)

    if sid in _SESSIONS:
        assistant = _SESSIONS[sid]
        assistant.config = config
        assistant.set_persona(persona, reset_history=True)
    else:
        assistant = CustomGPTAssistant(persona=persona, config=config)
        _SESSIONS[sid] = assistant

    return {
        "session_id": sid,
        "provider": assistant.resolve_provider(),
        "persona": asdict(assistant.persona),
        "system_prompt": assistant.system_prompt,
        "history": assistant.history,
    }


@app.post("/api/chat")
def chat_turn(req: ChatRequest) -> Dict[str, object]:
    """Send a user message and return the assistant's reply + updated history."""
    assistant = _SESSIONS.get(req.session_id)
    if assistant is None:
        raise HTTPException(status_code=404, detail="Session not found. Initialize session first.")

    try:
        reply = assistant.chat(req.message)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Provider error: {exc}") from exc

    return {
        "reply": reply,
        "provider": assistant.resolve_provider(),
        "history": assistant.history,
    }


@app.post("/api/reset")
def reset_session(req: ResetRequest) -> Dict[str, object]:
    """Clear conversation history for an active session."""
    assistant = _SESSIONS.get(req.session_id)
    if assistant is None:
        raise HTTPException(status_code=404, detail="Session not found.")
    assistant.reset()
    return {"status": "ok", "history": []}


@app.get("/api/export/{session_id}")
def export_markdown(session_id: str) -> PlainTextResponse:
    """Export the session transcript as a downloadable Markdown document."""
    assistant = _SESSIONS.get(session_id)
    if assistant is None:
        raise HTTPException(status_code=404, detail="Session not found.")
    return PlainTextResponse(
        content=assistant.export_transcript(),
        media_type="text/markdown",
        headers={"Content-Disposition": f'attachment; filename="{assistant.persona.id}_transcript.md"'},
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("server:app", host="127.0.0.1", port=8501, reload=False)
