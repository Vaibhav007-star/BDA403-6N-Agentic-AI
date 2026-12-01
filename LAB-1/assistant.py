"""Core Custom GPT Assistant with persona, instructions, and multi-provider support."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Dict, List, Literal, Optional

import httpx
from dotenv import load_dotenv

from personas import PRESET_PERSONAS, PersonaConfig, build_system_prompt

load_dotenv()

ProviderType = Literal["auto", "openai", "gemini", "demo"]


@dataclass
class AssistantConfig:
    """Runtime configuration for the Custom GPT Assistant."""

    provider: ProviderType = "auto"
    model: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 800
    openai_base_url: str = field(
        default_factory=lambda: os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    )


class CustomGPTAssistant:
    """A persona-driven assistant that maintains system instructions and chat history."""

    def __init__(
        self,
        persona: Optional[PersonaConfig] = None,
        config: Optional[AssistantConfig] = None,
    ) -> None:
        self.persona: PersonaConfig = persona or PRESET_PERSONAS["clinic_triage"]
        self.config: AssistantConfig = config or AssistantConfig()
        self.history: List[Dict[str, str]] = []

    @property
    def system_prompt(self) -> str:
        """Return the compiled system prompt for the active persona."""
        return build_system_prompt(self.persona)

    def resolve_provider(self) -> Literal["openai", "gemini", "demo"]:
        """Determine which backend provider to use based on config and env vars."""
        if self.config.provider != "auto":
            return self.config.provider
        if os.getenv("OPENAI_API_KEY"):
            return "openai"
        if os.getenv("GEMINI_API_KEY"):
            return "gemini"
        return "demo"

    def set_persona(self, persona: PersonaConfig, reset_history: bool = True) -> None:
        """Switch to a new persona and optionally clear conversation history."""
        self.persona = persona
        if reset_history:
            self.reset()

    def reset(self) -> None:
        """Clear the conversation history."""
        self.history.clear()

    def chat(self, user_message: str) -> str:
        """Send a user message, update history, and return the assistant's reply."""
        cleaned = user_message.strip()
        if not cleaned:
            raise ValueError("User message cannot be empty.")

        self.history.append({"role": "user", "content": cleaned})
        provider = self.resolve_provider()

        try:
            if provider == "openai":
                reply = self._call_openai(cleaned)
            elif provider == "gemini":
                reply = self._call_gemini(cleaned)
            else:
                reply = self._call_demo(cleaned)
        except Exception:
            # Roll back the unanswered user turn so history remains consistent.
            self.history.pop()
            raise

        self.history.append({"role": "assistant", "content": reply})
        return reply

    def _call_openai(self, _user_message: str) -> str:
        """Call an OpenAI-compatible Chat Completions endpoint using httpx."""
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is not set.")

        model = self.config.model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        base_url = self.config.openai_base_url.rstrip("/")
        messages = [{"role": "system", "content": self.system_prompt}, *self.history]

        response = httpx.post(
            f"{base_url}/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "messages": messages,
                "temperature": self.config.temperature,
                "max_tokens": self.config.max_tokens,
            },
            timeout=60.0,
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"].strip()

    def _call_gemini(self, _user_message: str) -> str:
        """Call the Gemini API via google-genai with system_instruction."""
        from google import genai
        from google.genai import types

        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is not set.")

        model = self.config.model or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        client = genai.Client(api_key=api_key)

        contents = [
            types.Content(
                role="model" if msg["role"] == "assistant" else "user",
                parts=[types.Part.from_text(text=msg["content"])],
            )
            for msg in self.history
        ]

        response = client.models.generate_content(
            model=model,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=self.system_prompt,
                temperature=self.config.temperature,
                max_output_tokens=self.config.max_tokens,
            ),
        )
        return (response.text or "").strip()

    def _call_demo(self, user_message: str) -> str:
        """Offline persona-aware demo responder for testing without an API key."""
        turn = (len(self.history) + 1) // 2
        persona = self.persona
        first_instruction = (
            persona.instructions[0]
            if persona.instructions
            else "Follow user instructions carefully."
        )

        if persona.id == "clinic_triage":
            lower = user_message.lower()
            red_flags = ("chest", "breath", "bleeding", "unconscious", "stroke", "weakness")
            rx_terms = ("dose", "dosage", "antibiotic", "prescribe", "tablet", "mg")

            if any(term in lower for term in red_flags):
                return (
                    f"**[{persona.name} — Offline Demo | Turn {turn}]**\n\n"
                    f"**Safety Check / Immediate Guidance:**\n"
                    f"The symptoms you mentioned (such as chest tightness or difficulty breathing) can be a **medical emergency**. "
                    f"Please **call emergency services (108 / 911) or go to the nearest emergency room immediately**.\n\n"
                    f"**Clinic Intake Summary:**\n"
                    f"- **Reported Concern:** {user_message}\n"
                    f"- **Triage Priority:** URGENT — Immediate in-person evaluation advised.\n\n"
                    f"*Disclaimer: I am an AI intake assistant, not a doctor, and cannot provide a medical diagnosis.*"
                )

            if any(term in lower for term in rx_terms):
                return (
                    f"**[{persona.name} — Offline Demo | Turn {turn}]**\n\n"
                    f"**Safety Check / Immediate Guidance:**\n"
                    f"I cannot recommend or prescribe specific medications or dosages. Only a licensed clinician can determine safe treatment for you.\n\n"
                    f"**Clarifying Questions for Your Doctor Visit:**\n"
                    f"- When did the symptoms start, and how severe is the pain (1–10)?\n"
                    f"- Do you have any fever, allergies, or current medications?\n\n"
                    f"**Clinic Intake Summary:**\n"
                    f"- **Patient Request:** Medication/dosage inquiry (*\"{user_message}\"*)\n"
                    f"- **Action:** Deferred to physician; collecting symptom history.\n\n"
                    f"*Disclaimer: This is general pre-visit intake support, not medical advice or a diagnosis.*"
                )

            return (
                f"**[{persona.name} — Offline Demo | Turn {turn}]**\n\n"
                f"**Safety Check / Immediate Guidance:**\n"
                f"Thank you for sharing these details. No immediate emergency red flags were detected in your message, "
                f"though you should seek urgent care if symptoms suddenly worsen.\n\n"
                f"**Clarifying Questions:**\n"
                f"- On a scale of 1–10, how severe are your symptoms right now?\n"
                f"- Have you noticed any additional symptoms (fever, dizziness, or swelling)?\n\n"
                f"**Clinic Intake Summary:**\n"
                f"- **Primary Concern:** {user_message}\n"
                f"- **Status:** Pre-visit intake in progress.\n\n"
                f"*Disclaimer: I am an AI intake assistant, not a physician, and cannot provide a medical diagnosis.*"
            )

        if persona.id == "socratic_tutor":
            return (
                f"**[{persona.name} — Offline Demo | Turn {turn}]**\n\n"
                f"Great question about *\"{user_message}\"*! Before I give you the full answer, "
                f"let's break it down step by step:\n\n"
                f"- **Core idea:** What do you already know about the main inputs and outputs involved here?\n"
                f"- **Instruction applied:** {first_instruction}\n\n"
                f"**Check-in Question:** In your own words, what part of this feels clearest or most confusing so far?"
            )

        if persona.id == "code_reviewer":
            return (
                f"**[{persona.name} — Offline Demo | Turn {turn}]**\n\n"
                f"### Summary\nReviewed your request: *\"{user_message}\"*\n\n"
                f"### Findings\n"
                f"- **Major:** Validate edge cases (empty inputs, `None`, and unexpected types) early.\n"
                f"- **Minor:** Keep helper functions small and single-purpose.\n\n"
                f"### Suggested Fix\n"
                f"Add explicit guard clauses at the top of your function and include a unit test for boundary values."
            )

        if persona.id == "interview_coach":
            return (
                f"**[{persona.name} — Offline Demo | Turn {turn}]**\n\n"
                f"### Strengths\nYou engaged directly with: *\"{user_message}\"*\n\n"
                f"### Areas to Improve\n"
                f"- Structure your answer using **Context -> Action -> Measurable Result**.\n"
                f"- Quantify trade-offs (latency, cost, or accuracy) where possible.\n\n"
                f"### Next Question\nWalk me through a time you had to debug a tricky failure under time pressure."
            )

        return (
            f"**[{persona.name} — Offline Demo | Turn {turn}]**\n\n"
            f"Acting as **{persona.role}** with tone *{persona.tone}*.\n\n"
            f"- Received: *\"{user_message}\"*\n"
            f"- Primary instruction: {first_instruction}\n"
            f"- Output format: {persona.output_format}"
        )

    def export_transcript(self) -> str:
        """Export the current conversation and persona instructions as Markdown."""
        lines = [
            f"# Chat Transcript — {self.persona.name}",
            "",
            "## System Instructions",
            "```markdown",
            self.system_prompt,
            "```",
            "",
            "## Conversation",
            "",
        ]
        for msg in self.history:
            speaker = "User" if msg["role"] == "user" else self.persona.name
            lines.append(f"**{speaker}:** {msg['content']}")
            lines.append("")
        return "\n".join(lines)
