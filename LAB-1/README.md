# Lab 1: Building a Custom GPT Assistant with a Persona and Instructions

**Course:** BDA403-6N – Agentic AI (B.Sc. Data Science)

---

## 1. Objectives
1. Design and build a customized GPT assistant for a real-world application (**AgriMitra — Smart Crop & Soil Advisor**, alongside additional presets `socratic_tutor`, `code_reviewer`, and `interview_coach`).
2. Explicitly define the assistant's **persona, objectives, instructions, constraints, and expected output format**.
3. Test the assistant using **five diverse prompts** covering conceptual analogies, debugging, active recall, anti-cheating guardrails, and uncertainty handling.
4. **Evaluate** the initial baseline responses (`v1`), **refine** the system instructions (`v2`), and document the improvements, screenshots, observations, and learning outcomes.

---

## 2. Project Structure

```text
LAB-1/
├── personas.py                        # PersonaConfig dataclass, build_system_prompt(), & 3 presets
├── assistant.py                       # CustomGPTAssistant (OpenAI, Gemini, or Offline Demo mode)
├── server.py                          # FastAPI backend for the Atelier GPT web application
├── static/                            # Editorial-themed HTML/CSS/JS frontend (index.html, styles.css, app.js)
├── app.py                             # Alternative Streamlit web UI + transcript export
├── cli.py                             # Terminal chat interface (/persona, /instructions, /reset, /exit)
├── evaluate_prompts.py                # 5-prompt test suite comparing v1 baseline vs v2 refined
├── Lab1_Custom_GPT_Assistant.ipynb    # Executable Jupyter Notebook for Lab 1
├── GPT_CONFIGURATION.md               # Copy-paste OpenAI Custom GPT builder configuration
├── EVALUATION_AND_REFINEMENT.md       # 5-prompt evaluation matrix, v1->v2 refinement & observations
├── screenshots/                       # Captured Streamlit UI & compiled instructions screenshots
├── tests/
│   └── test_assistant.py              # Automated pytest unit tests
├── .env.example                       # Template for optional API keys (never commit .env!)
├── requirements.txt                   # Python dependencies
└── README.md
```

---

## 3. Implementation Steps
1. **Structured Persona Modeling (`personas.py`):** Created `PersonaConfig` with `name`, `role`, `objectives`, `tone`, `target_audience`, `instructions`, `constraints`, `output_format`, and `conversation_starters`, plus `build_system_prompt()` to compile them into a deterministic Markdown system prompt.
2. **Multi-Provider Assistant (`assistant.py`):** Built `CustomGPTAssistant` supporting `OPENAI_API_KEY`, `GEMINI_API_KEY`, or deterministic **Offline Demo Mode** when no API key is present, with automatic rollback on failed requests and Markdown transcript export.
3. **Interactive Interfaces (`app.py` & `cli.py`):** Built a Streamlit web app with live persona customization, compiled system-prompt inspection, conversation starters, and a CLI for terminal testing.
4. **5-Prompt Evaluation & Refinement (`evaluate_prompts.py`):** Designed 5 test prompts (`P1`–`P5`), evaluated a minimal `v1` baseline, and refined `v2` with explicit objectives, length limits (<250 words), anti-hallucination guardrails, and mandatory Check-in Questions.

---

## 4. Execution Procedure

### Prerequisites
```powershell
cd LAB-1
pip install -r requirements.txt
```

### (Optional) Configure an API Key
Copy `.env.example` to `.env` and set either `OPENAI_API_KEY` or `GEMINI_API_KEY`.  
If neither is set, all scripts, tests, and the UI automatically run in **Offline Demo Mode**.

### Run the Atelier GPT Website (Recommended)
```powershell
python server.py
```
Then open `http://127.0.0.1:8501` in your browser.

### (Alternative) Run the Streamlit UI
```powershell
streamlit run app.py
```

### Run the 5-Prompt Evaluation (v1 vs v2)
```powershell
python evaluate_prompts.py
```

### Run the CLI
```powershell
python cli.py --persona socratic_tutor --show-instructions
```

### Run Automated Unit Tests
```powershell
python -m pytest tests -v
```

---

## 5. Output Screenshots

| Streamlit UI & Persona Builder | Socratic Tutor Chat Response | Compiled System Instructions |
|---|---|---|
| ![UI Overview](./screenshots/01_streamlit_ui_overview.png) | ![Chat Response](./screenshots/02_socratic_tutor_chat.png) | ![System Instructions](./screenshots/03_compiled_system_instructions.png) |

---

## 6. Observations & Learning Outcomes

### Key Observations
- **Specificity drives behavior:** The `v1` baseline (`"Explain concepts clearly"`) lacked structure, length bounds, and guardrails, whereas `v2` produced consistent, concise, Socratic responses ending with a Check-in Question.
- **Guardrails prevent misuse:** Explicit constraints against dumping full assignments (`P4`) and fabricating benchmarks (`P5`) are essential for educational AI assistants.
- **Modular prompt compilation:** Separating `PersonaConfig` fields from `build_system_prompt()` makes prompt iteration testable and version-controllable.

### Learning Outcomes
- Learned how to architect a **Custom GPT** using structured **Persona, Objectives, Instructions, Constraints, and Output Format** sections.
- Practiced **iterative prompt engineering** (`v1 -> v2`) using a repeatable 5-prompt evaluation suite.
- Built a production-clean, multi-provider Python application with automated `pytest` verification and zero hardcoded secrets.
