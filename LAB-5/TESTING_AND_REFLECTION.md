# Testing Results & Reflective Learning — Lab 5

## 1. Test Scenarios Overview

| Test Case | Scenario | Input Summary | Expected Behavior | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Test 1** | Simple collaborative task | 2-acre wheat farm, pH 6.2, low N, moderate rainfall | Sequential analysis -> agronomy advice -> action plan -> `TERMINATE` | Ready for live Groq key |
| **Test 2** | Complex multi-factor task | 5-acre rice farm, declining yield, salinity EC 3.8 dS/m, erratic monsoon, leaf blight | Multi-agent diagnosis across salinity, disease, and water stress | Ready for live Groq key |
| **Test 3** | Feedback & refinement | Farmer insists on water-intensive sugarcane in drought-prone sandy soil | `AgronomyAdvisor` critiques plan; `FarmActionRecommender` pivots to drought-tolerant crops | Ready for live Groq key |
| **Test 4** | Invalid / incomplete input | Empty string `""` and vague input `"help"` | Input validator rejects gracefully with clear error message; 0 API calls wasted | Verified locally |
| **Test 5** | Termination & final response | Verify `TextMentionTermination("TERMINATE")` & `MaxMessageTermination(9)` | Clean termination with consolidated report and saved JSON/text log | Ready for live Groq key |

> **Note:** Live LLM responses for Tests 1, 2, 3, and 5 require a valid `GROQ_API_KEY` in `.env` (or Colab Secrets). Test 4 (input validation & error handling) and all framework imports/client initialization were verified without an API key.

---

## 2. Reflective Learning Answers

1. **Why use a multi-agent system instead of a single prompt?**
   Separating responsibilities across `AgriDataAnalyst`, `AgronomyAdvisor`, and `FarmActionRecommender` prevents a single prompt from mixing raw data interpretation, scientific critique, and farmer-friendly communication. Each agent stays focused on its specialty, improving accuracy and readability.

2. **How does Group Chat collaboration improve output quality?**
   In `RoundRobinGroupChat`, each agent sees the full conversation history of prior agents. `AgronomyAdvisor` builds directly on `AgriDataAnalyst`'s quantitative findings, and `FarmActionRecommender` synthesizes both into an actionable plan, enabling built-in review and refinement.

3. **Why are termination conditions and message limits critical?**
   Combining `TextMentionTermination("TERMINATE")` with `MaxMessageTermination(max_messages=9)` prevents infinite agent loops, controls latency, and protects free-tier Groq API rate limits/quotas.

4. **What challenges were encountered and how were they solved?**
   - **API key security:** Solved using `python-dotenv` + `.env` excluded via `.gitignore`.
   - **Non-OpenAI model metadata in AutoGen v0.4:** Solved by configuring `model_info` with `ModelFamily.LLAMA_3_3_70B` on `OpenAIChatCompletionClient`.
   - **Invalid user inputs:** Solved with pre-flight input validation (`validate_farm_query`) and `try/except` error handling around API calls.
