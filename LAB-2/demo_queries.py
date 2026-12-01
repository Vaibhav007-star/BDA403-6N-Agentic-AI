"""Automated query demonstration script for Lab 2.

Tests:
1. Single-turn stateless queries
2. Multi-turn conversation with conversational memory recall
3. Basic exception handling (empty input + invalid API key)
"""

from __future__ import annotations

import sys
from pathlib import Path

from chat_assistant import AssistantAPIError, ChatConfig, OpenAIChatAssistant
from config import ConfigurationError, OpenAISettings, load_openai_settings


def run_demo() -> int:
    # Support reading LAB-1/.env as fallback if LAB-2/.env is not created yet.
    lab2_env = Path(__file__).resolve().parent / ".env"
    lab1_env = Path(__file__).resolve().parent.parent / "LAB-1" / ".env"
    env_to_use = lab2_env if lab2_env.exists() else lab1_env

    try:
        settings = load_openai_settings(env_file=env_to_use)
    except ConfigurationError as exc:
        print(f"[Config Error] {exc}", file=sys.stderr)
        return 1

    assistant = OpenAIChatAssistant(
        settings=settings,
        chat_config=ChatConfig(max_history_turns=5, max_tokens=700),
    )

    print("=" * 72)
    print(f"LAB 2 DEMO | Model: {settings.model} | Credential Source: {settings.source}")
    print("=" * 72)

    # 1. Single-Turn Queries
    single_queries = [
        "In 2 sentences, explain what an LLM token is.",
        "Give one real-world use of Python in smart agriculture.",
    ]
    print("\n--- 1. Single-Turn Conversations (Stateless) ---")
    for idx, q in enumerate(single_queries, start=1):
        reply = assistant.ask_once(q)
        print(f"\n[Single {idx}] User: {q}")
        print(f"Assistant: {reply}")
    print(f"\nMemory length after single-turn calls: {len(assistant.memory)} (expected 0)")

    # 2. Multi-Turn Conversation with Memory
    print("\n--- 2. Multi-Turn Conversation (With Conversational Memory) ---")
    multi_turns = [
        "Hi! I am Vaibhav, a B.Sc. Data Science student growing tomatoes on 2 acres.",
        "Which two soil sensors would help me most for irrigation?",
        "What is my name, what crop am I growing, and how many acres did I mention?",
    ]
    for idx, msg in enumerate(multi_turns, start=1):
        reply = assistant.chat(msg)
        print(f"\n[Turn {idx}] User: {msg}")
        print(f"Assistant: {reply}")
    print(f"\nStored memory messages: {len(assistant.memory)}")

    # 3. Exception Handling Verification
    print("\n--- 3. Exception Handling Verification ---")
    try:
        assistant.chat("   ")
    except ValueError as exc:
        print(f"[Caught ValueError] {exc}")

    bad_assistant = OpenAIChatAssistant(
        settings=OpenAISettings(
            api_key="invalid-test-key",
            model=settings.model,
            base_url=settings.base_url,
        )
    )
    try:
        bad_assistant.chat("Hello")
    except AssistantAPIError as exc:
        print(f"[Caught AssistantAPIError] {exc}")
        print(f"Memory rolled back cleanly: {len(bad_assistant.memory)} messages")

    return 0


if __name__ == "__main__":
    raise SystemExit(run_demo())
