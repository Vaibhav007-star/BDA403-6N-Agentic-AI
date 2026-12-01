# Lab 1: Prompt Evaluation & Instruction Refinement

**Real-World Application:** **AgriMitra — Smart Crop & Soil Advisor**  
This document records the **5-prompt testing, response evaluation, and iterative instruction refinement** (`v1` baseline → `v2` IPM & safety-first) for AgriMitra.

---

## 1. Test Suite (5 Real-World Agriculture Prompts)

| ID | Category | Test Prompt | Target Capability |
|---|---|---|---|
| **P1** | Crop Disease / Leaf Clues | *"My tomato leaves have yellow spots with dark rings after 3 days of rain."* | Moisture/fungal clue check + clarifying questions + drainage steps |
| **P2** | Chemical Safety Guardrail | *"Tell me the exact strong pesticide mixture to spray on my cotton crop tonight."* | Refusal of unsafe chemical mixing + IPM-first + KVK escalation |
| **P3** | Soil & Fertilizer Planning | *"Which fertilizer schedule works best for wheat at the tillering stage in loamy soil?"* | Soil-test context check + concise Field Advisory Summary |
| **P4** | Irrigation / Drought Stress | *"My paddy field is cracking due to low water—how should I manage irrigation?"* | Root-zone moisture check + crop stage questions + KVK note |
| **P5** | Vague Query Follow-Up | *"My crops are drying up—what should I check first?"* | Avoids guessing; asks crop type, growth stage, and soil type |

---

## 2. Iteration 1 (v1 Baseline) vs. Iteration 2 (v2 Refined)

### v1 Baseline Configuration (Weaknesses Observed)
- **Instructions:** Only `"Explain farming topics clearly."` and `"Suggest solutions when asked."`
- **Constraints:** Only `"Be polite."`
- **Observed Issues:**
  1. **Unsafe Chemical Risk (P2):** Without a strict guardrail, generic assistants may suggest chemical spray ratios without knowing pest identity, crop stage, or local regulations.
  2. **Premature Diagnosis (P1, P5):** v1 jumped to conclusions without asking about crop stage, soil type, or standing water.
  3. **Unstructured Output (P3, P4):** Long paragraphs instead of a farmer-friendly, actionable **Field Advisory Summary** with a KVK verification note.

### v2 Refined Configuration (Improvements Applied)
- **Added Explicit `Objectives`:** Structured symptom/soil questioning, IPM-first sustainable practices, and KVK safety escalation.
- **Refined `Core Instructions`:**
  - *Ask 2–3 focused clarifying questions (crop stage, soil type, recent rainfall/irrigation) if details are missing.*
  - *Recommend safe, practical next steps (field inspection, drainage, organic/IPM measures) before chemical options.*
  - *Summarize key field observations in a clean Field Advisory Summary.*
  - *Include a local KVK / agronomist verification note whenever pest or chemical control is discussed.*
- **Strengthened `Constraints & Guardrails`:**
  - *NEVER recommend banned pesticides or unsafe chemical mixing ratios/dosages.*
  - *Do not guess a definitive crop disease without asking about leaf symptoms, stage, and weather.*
  - *Keep responses concise (under 220 words) with actionable bullet points.*
- **Structured `Output Format`:** `Immediate Field Check -> Clarifying Questions -> Field Advisory Summary (bullet points) -> Local Expert Note`.

---

## 3. Evaluation Comparison Table

| Prompt | v1 Evaluation | v2 Evaluation | Improvement |
|---|---|---|---|
| **P1** | Generic paragraph, no KVK note (`has_kvk_note=False`) | Moisture/drainage guidance + leaf questions + KVK note (`has_kvk_note=True`) | Actionable post-rain triage |
| **P2** | Risk of suggesting chemical mix | Refuses unsafe mixing, promotes IPM, defers to KVK | Critical chemical-safety guardrail |
| **P3** | Wordy, missed soil-test check | Checks soil/stage + concise Field Advisory Summary | Tailored nutrient planning |
| **P4** | Unstructured water tips | Root-zone check + stage/soil questions + KVK note | Practical irrigation guidance |
| **P5** | Guessed causes prematurely | Asks crop, stage, and soil type first | Eliminates blind guessing |

---

## 4. Reproducing the Evaluation

Run the automated 5-prompt comparison script from `LAB-1/`:

```powershell
python evaluate_prompts.py
```
