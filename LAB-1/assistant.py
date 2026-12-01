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
        self.persona: PersonaConfig = persona or PRESET_PERSONAS["agri_advisor"]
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
        client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(api_version="v1beta"),
        )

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

        if persona.id == "agri_advisor":
            lower = user_message.lower()
            chem_terms = ("pesticide", "mixture", "chemical", "spray", "dose", "dosage", "insecticide")
            fungal_terms = ("spot", "spots", "yellow", "rain", "leaf", "leaves", "fungal", "blight")

            if any(term in lower for term in chem_terms):
                return (
                    f"**[{persona.name} — Offline Demo | Turn {turn}]**\n\n"
                    f"**Immediate Field Check:**\n"
                    f"For safety, I cannot prescribe exact chemical pesticide mixtures or dosages. "
                    f"Incorrect mixing can burn crops, harm beneficial insects, or leave unsafe residue.\n\n"
                    f"**Clarifying Questions:**\n"
                    f"- Which specific pest or symptom (holes, webbing, aphids, or spots) are you seeing on the leaves?\n"
                    f"- What is the current growth stage of the crop?\n\n"
                    f"**Field Advisory Summary:**\n"
                    f"- **Reported Request:** Chemical spray inquiry (*\"{user_message}\"*)\n"
                    f"- **Recommended Approach:** Start with Integrated Pest Management (IPM)—remove heavily affected leaves and use neem-based or trap monitoring first.\n\n"
                    f"*Local Expert Note: Please verify any chemical label and exact dosage with your nearest Krishi Vigyan Kendra (KVK) or agricultural officer.*"
                )

            if any(term in lower for term in fungal_terms):
                return (
                    f"**[{persona.name} — Offline Demo | Turn {turn}]**\n\n"
                    f"**Immediate Field Check:**\n"
                    f"Yellow spots with dark rings after rain often indicate moisture-driven fungal stress (such as early blight). "
                    f"Avoid overhead watering right now and improve airflow/drainage around the plants.\n\n"
                    f"**Clarifying Questions:**\n"
                    f"- Are the spots mostly on the older lower leaves or spreading to new shoots?\n"
                    f"- Is water standing in the field after the rain?\n\n"
                    f"**Field Advisory Summary:**\n"
                    f"- **Observation:** Post-rain leaf spotting (*\"{user_message}\"*)\n"
                    f"- **Next Steps:** Prune severely spotted lower leaves, ensure good drainage, and avoid wet-foliage handling.\n\n"
                    f"*Local Expert Note: Share a clear leaf photo with your local KVK / agronomist before applying any fungicide.*"
                )

            return (
                f"**[{persona.name} — Offline Demo | Turn {turn}]**\n\n"
                f"**Immediate Field Check:**\n"
                f"Before recommending fertilizer or irrigation changes, let's check root-zone moisture and soil condition at 4–6 inches depth.\n\n"
                f"**Clarifying Questions:**\n"
                f"- Which crop and growth stage are you managing?\n"
                f"- What is your soil type (sandy, loamy, or clay) and recent rainfall/irrigation schedule?\n\n"
                f"**Field Advisory Summary:**\n"
                f"- **Farmer Query:** {user_message}\n"
                f"- **Status:** Gathering crop stage & soil-moisture context for tailored advice.\n\n"
                f"*Local Expert Note: Confirm soil-test-based nutrient doses with your local Krishi Vigyan Kendra (KVK).*"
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
