# Testing Results & Reflective Learning — Lab 5

## 1. Test Scenarios Overview (Actual Observed Results)

| Test Case | Scenario | Input Summary | Observed Termination & Message Count | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Test 1** | Simple collaborative task | 2-acre wheat farm, pH 6.2, low N (140 kg/ha), moderate rainfall (450 mm) | `MaxMessageTermination(9)` reached (9 messages across `AgriDataAnalyst`, `AgronomyAdvisor`, `FarmActionRecommender`); also verified `TextMentionTermination("TERMINATE")` in 4 messages | **Passed** |
| **Test 2** | Complex multi-factor task | 5-acre rice farm, 30% yield drop, salinity EC 3.8 dS/m, pH 8.1, erratic monsoon, leaf blight | `MaxMessageTermination(9)` reached (9 messages) with multi-turn salinity, disease, and irrigation recovery plan | **Passed** |
| **Test 3** | Feedback & refinement | Farmer requests water-intensive sugarcane in drought-prone sandy soil (320 mm rain, no canal) | `MaxMessageTermination(9)` reached (9 messages); `AgronomyAdvisor` critiqued sugarcane viability and proposed drought-tolerant alternatives | **Passed** |
| **Test 4** | Invalid / incomplete input | Empty `""`, short `"help"`, off-topic `"Tell me a joke about space rockets."` | `InputValidationError` caught by `validate_farm_query()` (1 message from `Validator`; 0 API calls wasted) | **Passed** |
| **Test 5** | Termination & final response | 3-acre maize farm, pH 5.4, low P, high humidity | `MaxMessageTermination(9)` reached cleanly; consolidated response and JSON/TXT logs saved to `logs/` | **Passed** |

All raw group chat conversation logs are saved in [`logs/`](logs/).

---

## 2. Reflective Learning Answers

1. **Why use a multi-agent system instead of a single prompt?**
   Separating responsibilities across `AgriDataAnalyst`, `AgronomyAdvisor`, and `FarmActionRecommender` prevents a single prompt from mixing raw data interpretation, scientific critique, and farmer-friendly communication. Each agent stays focused on its specialty, improving accuracy and readability.

2. **How does Group Chat collaboration improve output quality?**
   In `RoundRobinGroupChat`, each agent sees the full conversation history of prior agents. `AgronomyAdvisor` builds directly on `AgriDataAnalyst`'s quantitative findings, and `FarmActionRecommender` synthesizes both into an actionable plan, enabling built-in review and refinement.

3. **Why are termination conditions and message limits critical?**
   Combining `TextMentionTermination("TERMINATE")` with `MaxMessageTermination(max_messages=9)` prevents infinite agent loops, controls latency, and protects free-tier Groq API rate limits/quotas (which we directly observed when hitting the 8,000 TPM free-tier ceiling and when `max_tokens=400` triggered the 9-message cap).

4. **What challenges were encountered and how were they solved?**
   - **API key security:** Solved using `python-dotenv` + `.env` excluded via `.gitignore`.
   - **Model availability & rate limits:** Verified available models on the Groq account (`openai/gpt-oss-20b`), configured `ModelFamily.ANY` in `OpenAIChatCompletionClient`, and added automatic `429 RateLimitError` retry/backoff + `max_tokens=400`.
   - **Invalid user inputs:** Solved with pre-flight input validation (`validate_farm_query`) and `try/except` error handling around API calls.
