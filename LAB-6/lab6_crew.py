"""
LAB 6: Implementing CrewAI Role-Based Agents with Task Coordination
Course: BDA403-6N Agentic AI | Class: 6BDA | Unit 3

Scenario: Placement Preparation Crew for Riya (Data Analyst role).
Uses Groq API via CrewAI's LiteLLM integration (instead of local Ollama).

Usage:
    1. Copy .env.example to .env and add your GROQ_API_KEY
    2. Run sequential process (Task 3):
       python lab6_crew.py --mode sequential
    3. Run hierarchical process (Task 4):
       python lab6_crew.py --mode hierarchical
"""

import argparse
import os
import time
from dotenv import load_dotenv
from crewai import Agent, Crew, LLM, Process, Task

# Load environment variables from .env (expects GROQ_API_KEY)
load_dotenv()


def build_llm() -> LLM:
    """Configure and return the Groq LLM instance for CrewAI."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key or api_key == "your_groq_api_key_here":
        raise ValueError(
            "GROQ_API_KEY is missing. Copy .env.example to .env and set your Groq API key."
        )

    return LLM(
        model="groq/openai/gpt-oss-120b",
        api_key=api_key,
        temperature=0.3,
    )


# ---------------------------------------------------------------------------
# TASK 5: Observability Callbacks
# ---------------------------------------------------------------------------
def step_callback(step_output) -> None:
    """Print a concise trace each time an agent completes a reasoning/tool step."""
    step_type = type(step_output).__name__
    thought = getattr(step_output, "thought", None)
    preview = f" | Thought: {thought[:80]}..." if thought else ""
    print(f"[STEP CALLBACK] Step type: {step_type}{preview}")


def task_callback(task_output) -> None:
    """Print which agent finished which task as soon as a task completes."""
    agent_name = getattr(task_output, "agent", "Unknown Agent")
    summary = getattr(task_output, "summary", "") or getattr(task_output, "description", "")
    print(f"\n[TASK CALLBACK] '{agent_name}' finished task -> {summary[:70]}...\n")


def create_agents(llm: LLM) -> dict[str, Agent]:
    """TASK 1: Define the three worker agents + Task 4 manager agent."""
    job_market_analyst = Agent(
        role="Job Market Analyst",
        goal="Extract the 5 most important technical and analytical skills from the Data Analyst job description.",
        backstory=(
            "You are a senior tech recruiter and labour-market researcher specializing in "
            "data analytics hiring. You cut through HR fluff to identify the exact core "
            "skills hiring managers test in interviews."
        ),
        llm=llm,
        allow_delegation=False,
        verbose=True,
    )

    skill_gap_advisor = Agent(
        role="Skill Gap Advisor",
        goal="Compare the top 5 required skills against Riya's current profile and rank her skill gaps by priority.",
        backstory=(
            "You are an experienced career counselor for final-year engineering and data "
            "science students. You evaluate a candidate's baseline honestly and prioritize "
            "what will give the highest placement impact in limited time."
        ),
        llm=llm,
        allow_delegation=False,
        verbose=True,
    )

    study_plan_coach = Agent(
        role="Study Plan Coach",
        goal="Create a practical, day-wise 2-week (14-day) placement preparation plan tailored to Riya's skill gaps.",
        backstory=(
            "You are a structured technical mentor who designs intensive 2-week sprint "
            "schedules with daily topics, hands-on mini-tasks, and interview revision."
        ),
        llm=llm,
        allow_delegation=False,
        verbose=True,
    )

    # TASK 4: Fourth role acting as manager in Process.hierarchical
    placement_officer = Agent(
        role="Placement Officer",
        goal="Coordinate the analyst, advisor, and coach to deliver an accurate, high-impact 2-week placement plan for Riya.",
        backstory=(
            "You are the college Training & Placement Officer overseeing final-year "
            "student readiness. You delegate tasks clearly, verify each specialist's "
            "output, and ensure the final plan directly addresses the target job."
        ),
        llm=llm,
        allow_delegation=True,
        verbose=True,
    )

    return {
        "job_market_analyst": job_market_analyst,
        "skill_gap_advisor": skill_gap_advisor,
        "study_plan_coach": study_plan_coach,
        "placement_officer": placement_officer,
    }


def create_tasks(agents: dict[str, Agent]) -> list[Task]:
    """TASK 2: Define tasks with {job_post}/{profile} placeholders and context chaining."""
    analyze_job_task = Task(
        description=(
            "Read the following Data Analyst job description and extract the 5 most "
            "important skills required for the role, with a brief reason for each:\n\n"
            "{job_post}"
        ),
        expected_output=(
            "A numbered list of the top 5 required skills for the Data Analyst role, "
            "each with a 1-sentence justification."
        ),
        agent=agents["job_market_analyst"],
    )

    skill_gap_task = Task(
        description=(
            "Compare the top 5 required skills from the Job Market Analyst against "
            "Riya's current profile below. Identify what she already knows, what is "
            "missing or weak, and rank her skill gaps by priority (High, Medium, Low):\n\n"
            "Candidate Profile:\n{profile}"
        ),
        expected_output=(
            "A structured skill-gap analysis comparing Riya's profile with the 5 "
            "required skills, ending with a prioritized list of gaps (High/Medium/Low)."
        ),
        agent=agents["skill_gap_advisor"],
        context=[analyze_job_task],  # Chained from Job Market Analyst
    )

    study_plan_task = Task(
        description=(
            "Using the prioritized skill gaps from the Skill Gap Advisor, build a "
            "realistic day-wise 2-week (Day 1 to Day 14) study and practice plan for "
            "Riya. Include daily focus topics, a small hands-on exercise, and mock "
            "interview prep on the final days."
        ),
        expected_output=(
            "A clean Markdown document with a Day 1 to Day 14 study plan tailored "
            "to Riya's prioritized gaps."
        ),
        agent=agents["study_plan_coach"],
        context=[skill_gap_task],  # Chained from Skill Gap Advisor
        output_file="riya_plan.md",
    )

    return [analyze_job_task, skill_gap_task, study_plan_task]


def run_crew(mode: str) -> None:
    """TASK 3 & TASK 4: Run the crew in sequential or hierarchical mode with observability."""
    llm = build_llm()
    agents = create_agents(llm)
    tasks = create_tasks(agents)

    worker_agents = [
        agents["job_market_analyst"],
        agents["skill_gap_advisor"],
        agents["study_plan_coach"],
    ]

    # Sample inputs for {job_post} and {profile}
    inputs = {
        "job_post": (
            "Role: Junior Data Analyst\n"
            "Requirements:\n"
            "- Strong SQL querying (joins, window functions, CTEs, aggregations)\n"
            "- Data cleaning & analysis in Python (Pandas, NumPy)\n"
            "- Interactive dashboards and KPI reporting in Power BI or Tableau\n"
            "- Advanced Excel (PivotTables, XLOOKUP, data modeling)\n"
            "- Statistics fundamentals (A/B testing, hypothesis testing) & clear "
            "stakeholder communication."
        ),
        "profile": (
            "Name: Riya (Final-year student)\n"
            "Current Skills: Python basics (loops, functions, lists/dicts), "
            "SQL basics (SELECT, WHERE, basic GROUP BY), and Excel (basic formulas and charts).\n"
            "Goal: Crack a Junior Data Analyst placement in 2 weeks."
        ),
    }

    if mode == "sequential":
        print("\n=== RUNNING TASK 3: Process.sequential ===\n")
        crew = Crew(
            agents=worker_agents,
            tasks=tasks,
            process=Process.sequential,
            verbose=True,
            output_log_file="crew_log.txt",
            step_callback=step_callback,
            task_callback=task_callback,
        )
    elif mode == "hierarchical":
        print("\n=== RUNNING TASK 4: Process.hierarchical ===\n")
        crew = Crew(
            agents=worker_agents,
            tasks=tasks,
            process=Process.hierarchical,
            manager_agent=agents["placement_officer"],
            verbose=True,
            output_log_file="crew_log.txt",
            step_callback=step_callback,
            task_callback=task_callback,
        )
    else:
        raise ValueError(f"Unsupported mode: {mode}")

    start_time = time.perf_counter()
    result = crew.kickoff(inputs=inputs)
    elapsed = time.perf_counter() - start_time

    print("\n" + "=" * 60)
    print(f"RUN COMPLETE ({mode.upper()}) in {elapsed:.2f} seconds")
    print("=" * 60)
    print("\n--- FINAL PLAN PREVIEW (also saved to riya_plan.md) ---\n")
    print(result)
    print("\n--- TASK 5: USAGE METRICS ---")
    print(crew.usage_metrics)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Lab 6: CrewAI Placement Preparation Crew (Groq)"
    )
    parser.add_argument(
        "--mode",
        choices=["sequential", "hierarchical"],
        default="sequential",
        help="Crew coordination process to run (default: sequential)",
    )
    args = parser.parse_args()
    run_crew(args.mode)
