# Lab 6: Implementing CrewAI Role-Based Agents with Task Coordination

**Course:** BDA403-6N Agentic AI | **Class:** 6BDA | **Unit:** 3  
**Scenario:** Placement Preparation Crew for Riya (Junior Data Analyst role)  
**LLM Provider:** Groq (`groq/openai/gpt-oss-120b`) via CrewAI LiteLLM  
**Live Web App (Vercel):** [https://lab6-placement-crew.vercel.app](https://lab6-placement-crew.vercel.app)

---

## Agent and Task Design

| Agent | Role | Goal | Task | Context Received |
| :--- | :--- | :--- | :--- | :--- |
| **Job Market Analyst** | `Job Market Analyst` | Extract the 5 most important technical and analytical skills from the Data Analyst job description. | `analyze_job_task` — Extract top 5 required skills from `{job_post}` with 1-sentence justifications. | None (receives `{job_post}` input) |
| **Skill Gap Advisor** | `Skill Gap Advisor` | Compare the top 5 required skills against Riya's profile and rank gaps by priority. | `skill_gap_task` — Compare required skills with `{profile}` and prioritize gaps (High/Medium/Low). | Output of `analyze_job_task` |
| **Study Plan Coach** | `Study Plan Coach` | Create a practical, day-wise 2-week (14-day) placement preparation plan. | `study_plan_task` — Generate Day 1–14 study plan and save to `riya_plan.md`. | Output of `skill_gap_task` |
| **Placement Officer** *(Task 4 Manager)* | `Placement Officer` | Coordinate the analyst, advisor, and coach to deliver an accurate, high-impact 2-week plan. | Manages `analyze_job_task`, `skill_gap_task`, and `study_plan_task` in `Process.hierarchical`. | Reviews & delegates across all worker agents |

---

## Folder Structure
```text
LAB-6/
├── lab6_crew.py          # Python script (supports --mode sequential / hierarchical)
├── lab6_crew.ipynb       # Jupyter Notebook version
├── .env.example          # Environment variable template (GROQ_API_KEY)
├── .gitignore            # Excludes .venv/ and .env
├── README.md             # Design table, observability, and comparison
├── outputs/
│   ├── riya_plan.md      # Generated 2-week placement plan
│   └── crew_log.txt      # CrewAI execution log
└── screenshots/          # Terminal screenshots of sequential & hierarchical runs
```

---

## Observability Summary
* **Log file:** `outputs/crew_log.txt` (captures agent thoughts, tool calls, and task outputs)
* **Callbacks:** `step_callback` and `task_callback` printed real-time agent step/task completions
* **Sequential Run (`Process.sequential`):** `12.13s` | `total_tokens=22,818` (`prompt=8,532`, `completion=14,286`)
* **Hierarchical Run (`Process.hierarchical`):** `40.27s` | `total_tokens=70,359` (`prompt=27,136`, `completion=43,223`)

---

## Process Comparison (150–200 words)
Both processes produced a complete, actionable 14-day Data Analyst study plan for Riya, but they differed significantly in coordination, latency, and token cost. `Process.sequential` completed in **12.13 seconds** using **22,818 tokens**, passing context linearly from the Job Market Analyst to the Skill Gap Advisor and finally to the Study Plan Coach. Its output was direct, well-structured, and avoided redundant back-and-forth.

In contrast, `Process.hierarchical` took **40.27 seconds** (roughly 3.3× longer) and consumed **70,359 tokens** (over 3× more) because the **Placement Officer** manager agent actively mediated every stage. Delegation was clearly visible in the verbose output and task callbacks: instead of specialist agents running autonomously, the Placement Officer broke down each task, delegated work to the appropriate specialist (`Job Market Analyst`, `Skill Gap Advisor`, `Study Plan Coach`), reviewed their responses, and synthesized the final deliverable. While the hierarchical run provided stronger oversight and verification, sequential execution was faster, cheaper, and equally effective for this linear 3-step workflow.
