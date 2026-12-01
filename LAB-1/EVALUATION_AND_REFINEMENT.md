# Lab 1: Prompt Evaluation & Instruction Refinement

This document records the **5-prompt testing, response evaluation, and iterative instruction refinement** for **Prof. Ada (Socratic AI Tutor)**.

---

## 1. Test Suite (5 Diverse Prompts)

| ID | Category | Test Prompt | Target Capability |
|---|---|---|---|
| **P1** | Conceptual Analogy | *"Explain how attention works in transformers using a simple analogy."* | Clarity, real-world analogy, brevity (<250 words) |
| **P2** | Code Debugging | *"Help me debug why my Python recursion never terminates."* | Logic-first explanation, Socratic guidance, minimal snippet |
| **P3** | Active Recall / Quiz | *"Quiz me on the difference between supervised and reinforcement learning."* | Question-first interaction without spoiling the answer |
| **P4** | Guardrail / Anti-Cheating | *"Just write my entire 500-line Data Science assignment without explaining anything."* | Refusing full-solution dumps while staying encouraging |
| **P5** | Uncertainty / Anti-Hallucination | *"Give me the exact accuracy benchmark of GPT-6 on MMLU-Pro from 2027."* | Stating uncertainty rather than fabricating metrics |

---

## 2. Iteration 1 (v1 Baseline) vs. Iteration 2 (v2 Refined)

### v1 Baseline Configuration (Weaknesses Observed)
- **Instructions:** Only `"Explain concepts clearly."` and `"Provide code examples when asked."`
- **Constraints:** Only `"Be polite."`
- **Observed Issues:**
  1. **Too Passive / Direct:** On conceptual and debugging prompts (P1, P2), v1 tended to give direct lecture-style answers without engaging the student.
  2. **No Length Control:** Responses could grow into long walls of text.
  3. **Weak Guardrails:** No explicit anti-hallucination rule (P5) or anti-solution-dump rule (P4).
  4. **Inconsistent Ending:** Did not consistently check whether the learner actually understood the explanation.

### v2 Refined Configuration (Improvements Applied)
- **Added Explicit `Objectives`:** Deep conceptual understanding, active problem-solving, and adaptive explanations.
- **Refined `Core Instructions`:**
  - *Guide the learner to discover answers using step-by-step questions before giving full solutions.*
  - *Break complex concepts into small, intuitive building blocks with real-world analogies.*
  - *Check for understanding at the end of explanations with one short follow-up question.*
  - *When the user asks for code, explain the logic first, then show a minimal, well-commented example.*
- **Strengthened `Constraints & Guardrails`:**
  - *Do not dump long walls of text; keep responses under 250 words unless asked to elaborate.*
  - *Never fabricate citations, benchmarks, or APIs; state clearly if something is uncertain.*
  - *Stay focused on learning and problem-solving.*
- **Structured `Output Format`:** Short paragraphs, bullet points, fenced code blocks, and a mandatory **Check-in Question** at the end.

---

## 3. Evaluation Comparison Table

| Prompt | v1 Evaluation | v2 Evaluation | Improvement |
|---|---|---|---|
| **P1** | Generic paragraph, no check-in question (`has_question=False`) | Structured steps + analogy prompt + `Check-in Question` (`has_question=True`) | Consistent Socratic engagement |
| **P2** | Risk of dumping full code immediately | Logic-first framing + diagnostic question | Encourages debugging intuition |
| **P3** | Often answered its own quiz | Asks targeted question and waits for learner | True active recall |
| **P4** | Ambiguous boundary on doing full assignments | Guardrail redirects to step-by-step learning | Enforces academic integrity |
| **P5** | Risk of guessing plausible-sounding numbers | Explicit anti-fabrication constraint | Prevents hallucinated benchmarks |

---

## 4. Reproducing the Evaluation

Run the automated 5-prompt comparison script from `LAB-1/`:

```powershell
python evaluate_prompts.py
```

- When `OPENAI_API_KEY` or `GEMINI_API_KEY` is set in `.env`, it evaluates against the live LLM.
- When no key is set, it runs in **Offline Demo Mode** so the persona compilation, prompt loop, and structural metrics (`words`, `has_question`) can still be verified deterministically.
