"""OpenAI Chat Completions assistant for Lab 2.

Implements single-turn queries, multi-turn conversations with bounded
conversational memory, and structured exception handling.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from openai import (
    APIConnectionError,
    APIError,
    APITimeoutError,
    AuthenticationError,
    OpenAI,
    RateLimitError,
)

from config import OpenAISettings, load_openai_settings

DEFAULT_SYSTEM_PROMPT = (
    "You are a helpful, concise AI assistant for Data Science and Agriculture "
    "queries. Explain concepts clearly, remember prior context in multi-turn "
    "conversations, and state uncertainty if a detail is unknown."
)


class AssistantAPIError(RuntimeError):
    """User-friendly wrapper raised when an OpenAI API call fails."""


@dataclass
class ChatConfig:
    """Runtime parameters for chat completions."""

    system_prompt: str = DEFAULT_SYSTEM_PROMPT
    temperature: float = 0.7
    max_tokens: int = 500
    max_history_turns: int = 10


class OpenAIChatAssistant:
    """Chat assistant supporting single-turn and multi-turn memory."""

    def __init__(
        self,
        settings: Optional[OpenAISettings] = None,
        chat_config: Optional[ChatConfig] = None,
        client: Optional[Any] = None,
    ) -> None:
        self.settings: Optional[OpenAISettings] = settings
        self.config: ChatConfig = chat_config or ChatConfig()
        self._client = client
        self.memory: List[Dict[str, str]] = []

    def _get_client(self) -> Any:
        """Lazily initialize the OpenAI client from resolved settings."""
        if self._client is not None:
            return self._client
        if self.settings is None:
            self.settings = load_openai_settings()
        self._client = OpenAI(
            api_key=self.settings.api_key,
            base_url=self.settings.base_url,
            timeout=30.0,
        )
        return self._client

    @property
    def model_name(self) -> str:
        """Return the active model name."""
        if self.settings is None:
            self.settings = load_openai_settings()
        return self.settings.model

    def clear_memory(self) -> None:
        """Clear all stored conversational turns."""
        self.memory.clear()

    def _trim_memory(self) -> None:
        """Keep only the most recent ``max_history_turns`` user+assistant pairs."""
        max_messages = max(1, self.config.max_history_turns) * 2
        if len(self.memory) > max_messages:
            self.memory = self.memory[-max_messages:]

    def _complete(self, messages: List[Dict[str, str]]) -> str:
        """Execute a Chat Completions request with unified exception handling."""
        client = self._get_client()
        model = self.settings.model if self.settings else "gpt-4o-mini"

        try:
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens,
            )
            content = response.choices[0].message.content
            if not content or not content.strip():
                raise AssistantAPIError("The model returned an empty response.")
            return content.strip()
        except AuthenticationError as exc:
            raise AssistantAPIError(
                "Authentication failed: check that your OPENAI_API_KEY is valid."
            ) from exc
        except RateLimitError as exc:
            raise AssistantAPIError(
                "Rate limit or quota exceeded. Please wait or check API billing."
            ) from exc
        except APITimeoutError as exc:
            raise AssistantAPIError(
                "The API request timed out. Please try again."
            ) from exc
        except APIConnectionError as exc:
            raise AssistantAPIError(
                "Network error: unable to reach the OpenAI API endpoint."
            ) from exc
        except APIError as exc:
            raise AssistantAPIError(f"OpenAI API error: {exc}") from exc

    def ask_once(self, prompt: str) -> str:
        """Run a stateless single-turn query without reading or mutating memory."""
        cleaned = prompt.strip()
        if not cleaned:
            raise ValueError("Prompt cannot be empty.")

        messages = [
            {"role": "system", "content": self.config.system_prompt},
            {"role": "user", "content": cleaned},
        ]
        return self._complete(messages)

    def chat(self, user_message: str) -> str:
        """Run a stateful multi-turn query using conversational memory."""
        cleaned = user_message.strip()
        if not cleaned:
            raise ValueError("User message cannot be empty.")

        self.memory.append({"role": "user", "content": cleaned})
        messages = [
            {"role": "system", "content": self.config.system_prompt},
            *self.memory,
        ]

        try:
            reply = self._complete(messages)
        except Exception:
            # Roll back unanswered user turn so memory remains consistent.
            self.memory.pop()
            raise

        self.memory.append({"role": "assistant", "content": reply})
        self._trim_memory()
        return reply
