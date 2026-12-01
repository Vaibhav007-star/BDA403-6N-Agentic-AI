# Lab 2: OpenAI API Integration with Python for Chat Completions

**Course:** BDA403-6N – Agentic AI (B.Sc. Data Science)

---

## 1. Objectives
1. Implement an AI assistant in Python using the official **`openai`** SDK (`Chat Completions` API).
2. Configure API credentials securely using **Google Colab Secrets** (`google.colab.userdata`) or **environment variables / `.env`** without hardcoding keys.
3. Implement both **single-turn** (`ask_once()`) and **multi-turn** (`chat()`) conversations.
4. Incorporate **bounded conversational memory** (`max_history_turns`) and **structured exception handling** (with memory rollback on failed API calls).
5. Test the assistant across diverse queries and document the outputs.

---

## 2. Project Structure

```text
LAB-2/
├── config.py                            # Secure credential loader (Colab Secrets -> .env / env vars)
├── chat_assistant.py                    # OpenAIChatAssistant (single-turn, multi-turn memory, exceptions)
├── server.py                            # FastAPI backend for the PulseChat web app (port 8502)
├── static/                              # Nordic Slate & Mint HTML/CSS/JS frontend
├── cli.py                               # Interactive CLI (--mode single|multi, /memory, /clear, /exit)
├── demo_queries.py                      # Automated single-turn, multi-turn, and exception test runner
├── Lab2_OpenAI_Chat_Completions.ipynb   # Google Colab / Jupyter Notebook for Lab 2
├── TEST_RESULTS.md                      # Documented query outputs and exception-handling verification
├── screenshots/                         # Terminal execution output screenshots
├── tests/
│   └── test_lab2.py                     # Automated pytest suite (6 tests)
├── .env.example                         # Credential template (never commit .env!)
├── requirements.txt                     # Python dependencies
└── README.md
```

---

## 3. Implementation Steps
1. **Secure Credentials (`config.py`):** Implemented `load_openai_settings()` to check `google.colab.userdata` first (for Google Colab) and fall back to `.env` / OS environment variables.
2. **Chat Completions & Memory (`chat_assistant.py`):**
   - `ask_once(prompt)` sends `[system, user]` without touching `self.memory`.
   - `chat(user_message)` appends the user turn, sends the full `self.memory` list, appends the assistant reply, and trims history to `max_history_turns` pairs.
   - `_complete(messages)` wraps `AuthenticationError`, `RateLimitError`, `APITimeoutError`, `APIConnectionError`, and `APIError` into `AssistantAPIError`, rolling back any unanswered user turn on failure.
3. **Interactive CLI & Demo (`cli.py` & `demo_queries.py`):** Built a terminal interface and an automated verification script covering single-turn, multi-turn memory recall, and error handling.

---

## 4. Execution Procedure

### Prerequisites
```powershell
cd LAB-2
python -m pip install -r requirements.txt
```

### Configure Credentials (Never Commit `.env`)
Copy `.env.example` to `.env` and set `OPENAI_API_KEY`:
```powershell
Copy-Item .env.example .env
```
*(In Google Colab, add `OPENAI_API_KEY` in the **Secrets** sidebar instead.)*

### Run the PulseChat Website (Recommended)
```powershell
python server.py
```
Then open `http://127.0.0.1:8502` in your browser.

### Run the Automated Demo Queries
```powershell
python demo_queries.py
```

### Run the Interactive CLI
```powershell
python cli.py --mode multi
```

### Run Automated Unit Tests
```powershell
python -m pytest tests -v
```

---

## 5. Output Screenshots

| Single-Turn Mode (Stateless, 0 Memory) | Multi-Turn Mode (Live Conversational Memory) |
|---|---|
| ![Single-Turn Chat](./screenshots/01_lab2_single_turn_chat.png) | ![Multi-Turn Memory Chat](./screenshots/02_lab2_multi_turn_memory.png) |

---

## 6. Observations & Learning Outcomes

### Key Observations
- **Stateless vs. Stateful:** `ask_once()` keeps memory at `0` messages, whereas `chat()` preserves prior turns so the model accurately recalls user details (name, crop, acreage) across turns.
- **Token Budget & Reasoning Models:** Reasoning-capable models consume output tokens for internal reasoning before generating `content`; setting an adequate `max_tokens` (e.g., `700`) prevents empty responses.
- **Transactional Memory Rollback:** Popping the unanswered user message when an API exception occurs prevents corrupted alternating `user`/`assistant` roles.

### Learning Outcomes
- Learned how to securely manage LLM API keys across **Google Colab Secrets** and local **`.env`** files.
- Implemented **Chat Completions** with sliding-window conversational memory and production-grade exception handling.
- Verified behavior with both live API calls and deterministic `pytest` unit tests.
