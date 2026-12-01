# Lab 2: Test Queries & Documented Results

**Execution Environment:** Python 3.12 · `openai>=1.50.0` · `OPENAI_API_KEY` loaded from `.env` (excluded from Git).  
**Model Tested:** `openai/gpt-oss-20b` (via OpenAI-compatible Chat Completions endpoint)

---

## 1. Single-Turn Queries (Stateless)

| Query | Prompt | Observed Result | Memory After Call |
|---|---|---|---|
| **S1** | *"In 2 sentences, explain what an LLM token is."* | Returned a concise 2-sentence explanation of tokenization and next-token prediction. | `0` messages |
| **S2** | *"Give one real-world use of Python in smart agriculture."* | Explained drone multispectral NDVI mapping using OpenCV/scikit-image for precision irrigation. | `0` messages |

---

## 2. Multi-Turn Conversation (With Conversational Memory)

| Turn | User Prompt | Observed Assistant Behavior | Stored Memory |
|---|---|---|---|
| **T1** | *"Hi! I am Vaibhav, a B.Sc. Data Science student growing tomatoes on 2 acres."* | Greeted Vaibhav and acknowledged the 2-acre tomato context. | `2` messages |
| **T2** | *"Which two soil sensors would help me most for irrigation?"* | Recommended **Soil Moisture Sensor** + **Soil EC / Salinity Sensor** tailored to the 2-acre tomato plot. | `4` messages |
| **T3** | *"What is my name, what crop am I growing, and how many acres did I mention?"* | Correctly recalled: **Name:** `Vaibhav`, **Crop:** `Tomatoes`, **Area:** `2 acres`. | `6` messages |

---

## 3. Exception Handling Verification

| Test Case | Trigger | Exception Handled | Memory State |
|---|---|---|---|
| **E1** | Empty/whitespace prompt (`"   "`) | Raised `ValueError("User message cannot be empty.")` | Unchanged |
| **E2** | Invalid `OPENAI_API_KEY` (`"invalid-test-key"`) | Caught `AuthenticationError` and raised `AssistantAPIError("Authentication failed...")` | Rolled back to `0` messages |
| **E3** | Missing `OPENAI_API_KEY` | `load_openai_settings()` raised `ConfigurationError` | N/A |

---

## 4. Automated Unit Tests (`pytest`)
All **6 tests** in `LAB-2/tests/test_lab2.py` passed (`test_load_openai_settings_missing_key_raises`, `test_load_openai_settings_from_env_file`, `test_single_turn_does_not_mutate_memory`, `test_multi_turn_memory_and_window_trimming`, `test_exception_handling_and_memory_rollback`, `test_empty_prompt_raises_value_error`).
