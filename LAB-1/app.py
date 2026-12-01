"""Streamlit web UI for Lab 1: Custom GPT Assistant with Persona & Instructions."""

import streamlit as st

from assistant import AssistantConfig, CustomGPTAssistant
from personas import PRESET_PERSONAS, PersonaConfig, build_system_prompt

st.set_page_config(
    page_title="Lab 1: Custom GPT Assistant",
    page_icon="🤖",
    layout="wide",
)


def _init_state() -> None:
    if "assistant" not in st.session_state:
        st.session_state.assistant = CustomGPTAssistant()
    if "active_persona_key" not in st.session_state:
        st.session_state.active_persona_key = "socratic_tutor"


def _build_custom_persona_form() -> PersonaConfig:
    st.subheader("Custom Persona Builder")
    name = st.text_input("Assistant Name", value="Sage (Custom Assistant)")
    role = st.text_input("Role", value="domain-specific research & writing assistant")
    tone = st.text_input("Tone & Style", value="Clear, concise, and practical.")
    audience = st.text_input("Target Audience", value="Students and engineers.")
    instructions_raw = st.text_area(
        "Core Instructions (one per line)",
        value=(
            "Break down complex topics into actionable steps.\n"
            "Give concrete examples before abstract theory.\n"
            "Ask a clarifying question if the request is ambiguous."
        ),
        height=100,
    )
    constraints_raw = st.text_area(
        "Constraints & Guardrails (one per line)",
        value=(
            "Do not invent facts or citations.\n"
            "Keep responses focused and under 300 words unless asked."
        ),
        height=80,
    )
    output_format = st.text_input(
        "Output Format",
        value="Use short headings and bullet points.",
    )

    instructions = [line.strip() for line in instructions_raw.splitlines() if line.strip()]
    constraints = [line.strip() for line in constraints_raw.splitlines() if line.strip()]

    return PersonaConfig(
        id="custom",
        name=name.strip() or "Custom Assistant",
        role=role.strip() or "helpful assistant",
        tone=tone.strip() or "Helpful and clear.",
        target_audience=audience.strip() or "General users.",
        instructions=instructions or ["Follow the user's instructions carefully."],
        constraints=constraints or ["Be accurate and honest about uncertainty."],
        output_format=output_format.strip() or "Clear markdown.",
    )


def main() -> None:
    _init_state()
    assistant: CustomGPTAssistant = st.session_state.assistant

    st.title("Lab 1: Custom GPT Assistant")
    st.caption("Build and test an AI assistant shaped by a structured persona and instructions.")

    with st.sidebar:
        st.header("1. Choose Persona")
        persona_options = {
            **{k: v.name for k, v in PRESET_PERSONAS.items()},
            "custom": "Custom Persona...",
        }
        selected_key = st.selectbox(
            "Persona Preset",
            options=list(persona_options.keys()),
            format_func=lambda k: persona_options[k],
            index=list(persona_options.keys()).index(st.session_state.active_persona_key),
        )

        if selected_key == "custom":
            persona = _build_custom_persona_form()
        else:
            persona = PRESET_PERSONAS[selected_key]

        if selected_key != st.session_state.active_persona_key or (
            selected_key == "custom" and persona != assistant.persona
        ):
            st.session_state.active_persona_key = selected_key
            assistant.set_persona(persona, reset_history=False)

        st.divider()
        st.header("2. Model & Provider")
        provider = st.selectbox(
            "Provider",
            options=["auto", "demo", "openai", "gemini"],
            help="'auto' uses OPENAI_API_KEY or GEMINI_API_KEY if set, otherwise 'demo'.",
        )
        temperature = st.slider("Temperature", 0.0, 1.5, 0.7, 0.1)
        assistant.config = AssistantConfig(provider=provider, temperature=temperature)
        st.info(f"Active backend: **{assistant.resolve_provider().upper()}**")

        st.divider()
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Reset Chat", use_container_width=True):
                assistant.reset()
                st.rerun()
        with col2:
            st.download_button(
                "Export MD",
                data=assistant.export_transcript(),
                file_name=f"{assistant.persona.id}_transcript.md",
                mime="text/markdown",
                use_container_width=True,
            )

        with st.expander("View Compiled System Instructions", expanded=False):
            st.code(build_system_prompt(assistant.persona), language="markdown")

    # Conversation starters when chat is empty
    if not assistant.history and assistant.persona.conversation_starters:
        st.markdown("**Try a conversation starter:**")
        starter_cols = st.columns(len(assistant.persona.conversation_starters))
        for idx, starter in enumerate(assistant.persona.conversation_starters):
            if starter_cols[idx].button(starter, key=f"starter_{idx}", use_container_width=True):
                try:
                    assistant.chat(starter)
                except Exception as exc:
                    st.error(f"Error: {exc}")
                st.rerun()

    # Render chat history
    for msg in assistant.history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Chat input
    if prompt := st.chat_input(f"Message {assistant.persona.name}..."):
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    reply = assistant.chat(prompt)
                    st.markdown(reply)
                except Exception as exc:
                    st.error(f"Error: {exc}")


if __name__ == "__main__":
    main()
