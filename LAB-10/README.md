# LAB 10: Systematic Prompt Engineering with Evaluation Rubrics

**Course:** BDA403-6N Agentic AI | **Class:** 6BDA  
**Scenario:** CampusBot Quiz Generator (5-question MCQ JSON generator for 6th-semester students)  
**Model & API:** `openai/gpt-oss-120b` (`reasoning_effort="low"`, `temperature=0.7`) via Groq OpenAI-compatible API

---

## Task 1: Test Set & Evaluation Rubric

### 1a. 5 Syllabus Test Topics
1. `CrewAI processes (sequential vs hierarchical)`
2. `Behavior trees in autonomous agents`
3. `Retrieval-Augmented Generation (RAG)`
4. `PEAS task environment framework`
5. `Reactive vs deliberative agents`

### 1b. 5-Criterion Evaluation Rubric (1–5 Scale)

| Criterion | Score 1 (Poor) | Score 3 (Acceptable) | Score 5 (Excellent) |
| :--- | :--- | :--- | :--- |
| **Correctness** | Multiple factual errors, wrong answers marked correct, or missing explanations. | Mostly accurate, with minor imprecision or missing/weak explanations. | All 5 questions and one-line explanations are 100% factually accurate. |
| **One Correct Option & Distractors** | Ambiguous answers, multiple correct options, or trivial/absurd distractors. | Correct answer is clear, but some distractors are weak or repetitive. | Exactly one unambiguously correct option per question with 3 plausible distractors. |
| **Clarity** | Confusing, poorly worded, or incomplete questions/options. | Understandable but wordy, awkward, or slightly ambiguous phrasing. | Crisp, unambiguous academic phrasing suitable for 6th-semester students. |
| **Difficulty Match** | Missing difficulty labels or labels clearly contradict question complexity. | Labels mostly align, with 1–2 mismatched or overly trivial questions. | All difficulty labels (`Easy`/`Medium`/`Hard`) accurately match cognitive demand. |
| **Format (Valid JSON & Fields)** | Not valid JSON or missing major structure. | Valid JSON (or wrapped in markdown fences) but missing or misnamed fields. | Strict raw valid JSON matching the exact required schema with all fields present. |

---

## Task 2: Prompt Versions & Change Log

All five prompts are stored in `prompts/v1.txt` through `prompts/v5.txt`.

| Version | Technique Added | What Changed | Why |
| :--- | :--- | :--- | :--- |
| **v1** | Baseline (zero-shot) | Single plain sentence asking for a 5-question MCQ in JSON. | Establishes an unguided baseline to measure default model behavior. |
| **v2** | Role & Audience | Added university examiner persona for 6th-semester Agentic AI students. | Aligns question depth, terminology, and rigor with undergraduate level. |
| **v3** | Constraints & Output Schema | Added explicit 5-question/4-option rules, difficulty/explanation rules, and exact raw JSON schema (no fences). | Eliminates schema drift (`quizTitle`/`answer` vs `correct_answer`) and markdown wrappers. |
| **v4** | Few-Shot Example | Added one complete sample question on an unrelated topic ("Binary Search Algorithm"). | Anchors field formatting, option style, and one-line explanation structure. |
| **v5** | Self-Check Step | Added a pre-output verification checklist for factual accuracy, exact string match, and JSON validity. | Catches subtle errors like mismatched `correct_answer` strings or weak distractors. |

---

## Task 3: Automatic Checks (75 Outputs)

All 5 versions were run across all 5 topics 3 times (`5 × 5 × 3 = 75` outputs) at `temperature=0.7` and saved to `results.csv`.

| Version | Valid Raw JSON (%) | Exactly 5 Questions (%) | 4 Options Each (%) | 1 Matching Answer (%) | Overall Pass Rate (%) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **v1** | 0.0% | 0.0% | 0.0% | 0.0% | **0.0%** |
| **v2** | 0.0% | 0.0% | 0.0% | 0.0% | **0.0%** |
| **v3** | 100.0% | 100.0% | 100.0% | 93.3% | **93.3%** |
| **v4** | 100.0% | 100.0% | 100.0% | 100.0% | **100.0%** |
| **v5** | 100.0% | 100.0% | 100.0% | 100.0% | **100.0%** |

---

## Task 4: Human vs LLM-as-Judge Comparison (25 Run-1 Outputs)

- **Outputs differing by > 1.0 point:** **7 / 25** (all in `v1` and `v2`, with `abs_diff` between `1.2` and `1.6`).
- **Example where the judge was wrong:** On `v2` for `Retrieval-Augmented Generation (RAG)` (Run 1), the judge awarded **5/5 on Format** and **5/5 on Difficulty Match** (average `5.0`), whereas the human score was `3.4`. In reality, the `v2` output was wrapped in ````json` markdown fences, used non-standard keys (`answer` instead of `correct_answer`), and completely omitted the `difficulty` field. The judge overlooked structural schema violations and hallucinated compliance with missing difficulty labels.

---

## Task 5: Results, Chart & Analysis

### Summary Results Table

| Version | Auto-check pass rate | Avg human score | Avg judge score | Consistency across 3 runs |
| :--- | :---: | :---: | :---: | :---: |
| **v1** | 0.0% | 2.84 / 5 | 4.24 / 5 | 0.0% |
| **v2** | 0.0% | 3.52 / 5 | 4.48 / 5 | 0.0% |
| **v3** | 93.3% | 4.88 / 5 | 4.92 / 5 | 80.0% |
| **v4** | 100.0% | 4.80 / 5 | 4.80 / 5 | 100.0% |
| **v5** | 100.0% | 4.84 / 5 | 4.76 / 5 | 100.0% |

*(Consistency across 3 runs = percentage of the 5 topics where all 3 runs passed every automatic check.)*

![Average Rubric Score by Prompt Version](scores_chart.png)

### Analysis

Adding explicit constraints and an exact JSON schema in **v3** produced the biggest improvement: the automatic check pass rate jumped from **0.0%** (`v1` and `v2`) to **93.3%**, consistency across 3 runs rose from **0.0%** to **80.0%**, and average human rubric scores climbed from **2.84** to **4.88**. Without schema constraints, `v1` and `v2` consistently failed automated parsing. By contrast, adding a role and audience in **v2** gave zero improvement in structural reliability (**0.0%** auto-check pass rate), though it improved question depth and explanation inclusion (**2.84 → 3.52** human score). Similarly, **v4** (few-shot) and **v5** (self-check) yielded minimal rubric gains over `v3` because `v3` already saturated clarity and formatting, though they pushed auto-check pass rate and 3-run consistency to **100.0%**.

Two typical failure cases observed were: (1) **Schema drift and markdown fencing** in `v1`/`v2`, where outputs started with ````json` and used keys like `quizTitle` or `answer` instead of `correct_answer`, breaking automated parsers; and (2) a **Unicode character mismatch** in `v3` (`RAG`, Run 2, Q3), where `options` used a non-breaking hyphen (`Bi‑encoder`) while `correct_answer` used an ASCII hyphen (`Bi-encoder`), causing exact-match validation to fail.

I recommend **v5** for production CampusBot because it achieves **100.0%** auto-check pass rate, **100.0%** consistency across runs, and explicitly guards against subtle string-matching and factual errors via its self-check step.
