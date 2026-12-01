"""Secure API credential loader for Lab 2.

Supports both Google Colab Secrets (``google.colab.userdata``) and local
environment variables / ``.env`` files without hardcoding credentials.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv


class ConfigurationError(RuntimeError):
    """Raised when required API credentials are missing or invalid."""


@dataclass(frozen=True)
class OpenAISettings:
    """Resolved OpenAI API configuration."""

    api_key: str
    model: str = "gpt-4o-mini"
    base_url: str = "https://api.openai.com/v1"
    source: str = "environment"


def _read_colab_secret(name: str) -> Optional[str]:
    """Attempt to read a secret from Google Colab if running inside Colab."""
    try:
        from google.colab import userdata  # type: ignore[import-not-found]

        value = userdata.get(name)
        return value.strip() if isinstance(value, str) and value.strip() else None
    except Exception:
        return None


def load_openai_settings(env_file: Optional[Path] = None) -> OpenAISettings:
    """Load OpenAI credentials securely from Colab Secrets or environment/.env.

    Search order:
    1. Google Colab Secrets (when running inside Google Colab).
    2. Local ``.env`` file (if present) and OS environment variables.
    """
    colab_key = _read_colab_secret("OPENAI_API_KEY")
    if colab_key:
        model = _read_colab_secret("OPENAI_MODEL") or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        base_url = _read_colab_secret("OPENAI_BASE_URL") or os.getenv(
            "OPENAI_BASE_URL", "https://api.openai.com/v1"
        )
        return OpenAISettings(
            api_key=colab_key,
            model=model,
            base_url=base_url,
            source="google_colab_secrets",
        )

    target_env = env_file or (Path(__file__).resolve().parent / ".env")
    if target_env.exists():
        load_dotenv(target_env, override=bool(env_file))
    else:
        load_dotenv()

    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise ConfigurationError(
            "OPENAI_API_KEY is not configured. Set it in Google Colab Secrets, "
            "as an environment variable, or in LAB-2/.env."
        )

    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini"
    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").strip()
    return OpenAISettings(
        api_key=api_key,
        model=model,
        base_url=base_url or "https://api.openai.com/v1",
        source="environment",
    )
