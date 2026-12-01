# BDA403-6N – Agentic AI

**Course:** B.Sc. Data Science — Introduction to AI Agents and Large Language Models  
**Author:** Vaibhav (`Vaibhav007-star`)

---

## Repository Structure

```text
BDA403-6N-Agentic-AI/
├── LAB-1/          # Lab 1: Building a Custom GPT Assistant with a Persona and Instructions
├── LAB-2/          # Lab 2: OpenAI API Integration with Python for Chat Completions (upcoming)
├── .gitignore
└── README.md
```

---

## Lab Experiments

### [Lab 1: Building a Custom GPT Assistant with a Persona and Instructions](./LAB-1/README.md)
- **Objective:** Design, configure, test, evaluate, and refine a Custom GPT Assistant for a real-world application with well-defined persona, objectives, instructions, constraints, and expected output format.
- **Deliverables:** Python implementation (`personas.py`, `assistant.py`, `app.py`, `cli.py`), Jupyter Notebook (`Lab1_Custom_GPT_Assistant.ipynb`), GPT configuration instructions (`GPT_CONFIGURATION.md`), 5-prompt evaluation & instruction refinement log (`EVALUATION_AND_REFINEMENT.md`), automated tests (`tests/test_assistant.py`), and output screenshots (`screenshots/`).

### [Lab 2: OpenAI API Integration with Python for Chat Completions](./LAB-2/README.md)
- **Objective:** Implement a Python AI assistant using the `openai` SDK with secure credential handling (Colab Secrets & `.env`), single-turn & multi-turn conversations, bounded conversational memory, and structured exception handling.
- **Deliverables:** `config.py`, `chat_assistant.py`, `cli.py`, `demo_queries.py`, `Lab2_OpenAI_Chat_Completions.ipynb`, `TEST_RESULTS.md`, `tests/test_lab2.py`, and output screenshots.

---

## Security & Academic Integrity
- No API keys, tokens, or secrets are stored in this repository. All credentials are loaded via environment variables (`.env`, excluded via `.gitignore`) or Google Colab Secrets.
- All code is documented, modular, and tested.
