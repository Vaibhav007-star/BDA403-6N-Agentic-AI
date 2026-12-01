"""Interactive CLI for Lab 1: Custom GPT Assistant with Persona & Instructions."""

import argparse
import sys

from assistant import AssistantConfig, CustomGPTAssistant
from personas import PRESET_PERSONAS


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Lab 1: Custom GPT Assistant with a Persona and Instructions"
    )
    parser.add_argument(
        "--persona",
        choices=list(PRESET_PERSONAS.keys()),
        default="socratic_tutor",
        help="Initial persona preset to load.",
    )
    parser.add_argument(
        "--provider",
        choices=["auto", "openai", "gemini", "demo"],
        default="auto",
        help="LLM backend provider (default: auto).",
    )
    parser.add_argument(
        "--show-instructions",
        action="store_true",
        help="Print the compiled system instructions on startup.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    assistant = CustomGPTAssistant(
        persona=PRESET_PERSONAS[args.persona],
        config=AssistantConfig(provider=args.provider),
    )

    print("=" * 60)
    print(f"Custom GPT Assistant: {assistant.persona.name}")
    print(f"Backend provider: {assistant.resolve_provider().upper()}")
    print("Commands: /persona <id>, /instructions, /reset, /exit")
    print(f"Available personas: {', '.join(PRESET_PERSONAS.keys())}")
    print("=" * 60)

    if args.show_instructions:
        print("\n[System Instructions]\n")
        print(assistant.system_prompt)
        print("-" * 60)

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

        if user_input == "/reset":
            assistant.reset()
            print("[System] Conversation history cleared.")
            continue

        if user_input == "/instructions":
            print("\n[System Instructions]\n")
            print(assistant.system_prompt)
            continue

        if user_input.startswith("/persona"):
            parts = user_input.split(maxsplit=1)
            if len(parts) < 2 or parts[1] not in PRESET_PERSONAS:
                print(f"[System] Usage: /persona <{'|'.join(PRESET_PERSONAS.keys())}>")
                continue
            assistant.set_persona(PRESET_PERSONAS[parts[1]])
            print(f"[System] Switched persona to: {assistant.persona.name} (history reset)")
            continue

        try:
            reply = assistant.chat(user_input)
            print(f"\n{assistant.persona.name}:\n{reply}")
        except Exception as exc:
            print(f"\n[Error] {exc}", file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
