"""Interactive CLI for Lab 2: OpenAI Chat Completions Assistant."""

from __future__ import annotations

import argparse
import sys

from chat_assistant import AssistantAPIError, OpenAIChatAssistant
from config import ConfigurationError, load_openai_settings


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Lab 2: OpenAI API Chat Completions Assistant"
    )
    parser.add_argument(
        "--mode",
        choices=["single", "multi"],
        default="multi",
        help="Conversation mode: 'single' (stateless) or 'multi' (with memory).",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        settings = load_openai_settings()
    except ConfigurationError as exc:
        print(f"[Config Error] {exc}", file=sys.stderr)
        return 1

    assistant = OpenAIChatAssistant(settings=settings)
    print("=" * 64)
    print("Lab 2: OpenAI Chat Completions Assistant")
    print(f"Model: {settings.model} | Mode: {args.mode.upper()} | Source: {settings.source}")
    print("Commands: /memory, /clear, /exit")
    print("=" * 64)

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            return 0

        if not user_input:
            continue
        if user_input == "/exit":
            print("Goodbye!")
            return 0
        if user_input == "/clear":
            assistant.clear_memory()
            print("[System] Conversational memory cleared.")
            continue
        if user_input == "/memory":
            print(f"[System] Stored messages: {len(assistant.memory)}")
            for idx, msg in enumerate(assistant.memory, start=1):
                print(f"  {idx}. {msg['role']}: {msg['content'][:80]}")
            continue

        try:
            if args.mode == "single":
                reply = assistant.ask_once(user_input)
            else:
                reply = assistant.chat(user_input)
            print(f"\nAssistant:\n{reply}")
        except (ValueError, AssistantAPIError) as exc:
            print(f"\n[Handled Error] {exc}", file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
