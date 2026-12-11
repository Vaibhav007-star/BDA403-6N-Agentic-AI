"""LAB 10: Systematic Prompt Engineering with Evaluation Rubrics."""

import argparse
import json
import os
import time
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI, RateLimitError

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
PROMPTS_DIR = BASE_DIR / "prompts"
RESULTS_CSV = BASE_DIR / "results.csv"
AUTO_CHECK_CSV = BASE_DIR / "auto_check_results.csv"
JUDGE_CSV = BASE_DIR / "judge_scores.csv"
HUMAN_CSV = BASE_DIR / "human_scores.csv"
CHART_PATH = BASE_DIR / "scores_chart.png"

TOPICS = [
    "CrewAI processes (sequential vs hierarchical)",
    "Behavior trees in autonomous agents",
    "Retrieval-Augmented Generation (RAG)",
    "PEAS task environment framework",
    "Reactive vs deliberative agents",
]

VERSIONS = ["v1", "v2", "v3", "v4", "v5"]
NUM_RUNS = 3
TEMPERATURE = 0.7
SLEEP_SECONDS = float(os.getenv("SLEEP_SECONDS", "3.0"))
MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

RUBRIC_TEXT = """Evaluation Rubric (score each criterion 1 to 5):
1. Correctness:
   - 1: Multiple factual errors or wrong answers marked correct.
   - 3: Mostly accurate, with minor imprecision or 1 weak explanation.
   - 5: All 5 questions and explanations are 100% factually accurate.
2. One_Correct_Option_And_Distractors:
   - 1: Ambiguous answers, multiple correct options, or trivial/absurd distractors.
   - 3: Correct answer is clear, but some distractors are weak or repetitive.
   - 5: Exactly one unambiguously correct option per question with 3 plausible distractors.
3. Clarity:
   - 1: Confusing, poorly worded, or incomplete questions/options.
   - 3: Understandable but wordy, awkward, or slightly ambiguous phrasing.
   - 5: Crisp, unambiguous academic phrasing suitable for 6th-semester students.
4. Difficulty_Match:
   - 1: Missing difficulty labels or labels clearly contradict question complexity.
   - 3: Labels mostly align, with 1-2 mismatched or overly trivial questions.
   - 5: All difficulty labels (Easy/Medium/Hard) accurately match cognitive demand.
5. Format:
   - 1: Not valid JSON or missing major structure.
   - 3: Valid JSON (or wrapped in markdown fences) but missing/misnamed fields.
   - 5: Strict raw valid JSON matching the exact required schema with all fields present."""


def get_client() -> OpenAI:
    api_key = os.getenv("GROQ_API_KEY")
    base_url = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1")
    if not api_key:
        raise ValueError("GROQ_API_KEY is not set in .env")
    return OpenAI(api_key=api_key, base_url=base_url, timeout=30.0)


def call_llm(client: OpenAI, prompt: str, temperature: float = TEMPERATURE) -> str:
    """Call the LLM with simple exponential backoff on rate limits or transient errors."""
    delay = 5
    for attempt in range(5):
        try:
            kwargs = {
                "model": MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": temperature,
            }
            if "gpt-oss" in MODEL:
                kwargs["reasoning_effort"] = "low"
            resp = client.chat.completions.create(**kwargs)
            return (resp.choices[0].message.content or "").strip()
        except Exception as exc:
            if attempt == 4:
                raise exc
            print(f"API error ({type(exc).__name__}), sleeping {delay}s...", flush=True)
            time.sleep(delay)
            delay *= 2
    return ""


def run_generations() -> None:
    """Task 3a: Run 5 versions x 5 topics x 3 runs = 75 outputs and save to results.csv."""
    client = get_client()
    existing = set()
    rows = []

    if RESULTS_CSV.exists():
        df_existing = pd.read_csv(RESULTS_CSV)
        rows = df_existing.to_dict("records")
        for r in rows:
            existing.add((r["version"], r["topic"], int(r["run"])))
        print(f"Resuming from {len(existing)} existing outputs in {RESULTS_CSV.name}.")

    total = len(VERSIONS) * len(TOPICS) * NUM_RUNS
    count = len(existing)

    for version in VERSIONS:
        template = (PROMPTS_DIR / f"{version}.txt").read_text(encoding="utf-8")
        for topic in TOPICS:
            prompt = template.format(topic=topic)
            for run in range(1, NUM_RUNS + 1):
                if (version, topic, run) in existing:
                    continue
                count += 1
                print(f"[{count}/{total}] Generating {version} | {topic} | run {run}...", flush=True)
                output = call_llm(client, prompt, temperature=TEMPERATURE)
                rows.append(
                    {
                        "version": version,
                        "topic": topic,
                        "run": run,
                        "output": output,
                    }
                )
                pd.DataFrame(rows).to_csv(RESULTS_CSV, index=False, encoding="utf-8")
                time.sleep(SLEEP_SECONDS)

    print(f"Saved all {len(rows)} outputs to {RESULTS_CSV.name}.")


def check_single_output(raw_output: str) -> dict:
    """Automatically verify JSON validity, 5 questions, 4 options, 1 matching answer."""
    result = {
        "valid_json": False,
        "five_questions": False,
        "four_options_each": False,
        "one_matching_answer": False,
        "all_passed": False,
    }
    if not isinstance(raw_output, str):
        return result

    try:
        data = json.loads(raw_output.strip())
        result["valid_json"] = True
    except json.JSONDecodeError:
        return result

    if isinstance(data, dict):
        questions = data.get("questions")
    elif isinstance(data, list):
        questions = data
    else:
        return result

    if not isinstance(questions, list) or len(questions) != 5:
        return result
    result["five_questions"] = True

    four_opts = True
    one_match = True
    for q in questions:
        if not isinstance(q, dict):
            four_opts = False
            one_match = False
            break
        opts = q.get("options")
        if not isinstance(opts, list) or len(opts) != 4:
            four_opts = False
            one_match = False
            break
        ans = q.get("correct_answer")
        if not isinstance(ans, str) or opts.count(ans) != 1:
            one_match = False

    result["four_options_each"] = four_opts
    result["one_matching_answer"] = one_match
    result["all_passed"] = (
        result["valid_json"]
        and result["five_questions"]
        and result["four_options_each"]
        and result["one_matching_answer"]
    )
    return result


def run_auto_checks() -> pd.DataFrame:
    """Task 3b: Run automatic Python checks on all 75 outputs and report pass rates."""
    df = pd.read_csv(RESULTS_CSV)
    checks = [check_single_output(out) for out in df["output"]]
    check_df = pd.concat([df[["version", "topic", "run"]], pd.DataFrame(checks)], axis=1)
    check_df.to_csv(AUTO_CHECK_CSV, index=False, encoding="utf-8")

    print("\n=== Automatic Check Pass Rates by Version ===")
    summary = check_df.groupby("version")[
        ["valid_json", "five_questions", "four_options_each", "one_matching_answer", "all_passed"]
    ].mean() * 100
    print(summary.round(1).to_string())
    return check_df


def run_judge() -> pd.DataFrame:
    """Task 4b: Score run 1 of every (version, topic) pair (25 outputs) using LLM-as-judge."""
    client = get_client()
    df = pd.read_csv(RESULTS_CSV)
    subset = df[df["run"] == 1].copy()

    existing = set()
    rows = []
    if JUDGE_CSV.exists():
        df_existing = pd.read_csv(JUDGE_CSV)
        rows = df_existing.to_dict("records")
        for r in rows:
            existing.add((r["version"], r["topic"]))

    judge_template = """You are an expert evaluator grading an AI-generated 5-question MCQ quiz on the topic "{topic}".

{rubric}

Here is the quiz output to evaluate:
---
{output}
---

Score each of the 5 criteria from 1 to 5 and provide a short 1-sentence reason for each.
Return ONLY valid raw JSON (no markdown fences) with this exact structure:
{{
  "Correctness": {{"score": 1, "reason": "..."}},
  "One_Correct_Option_And_Distractors": {{"score": 1, "reason": "..."}},
  "Clarity": {{"score": 1, "reason": "..."}},
  "Difficulty_Match": {{"score": 1, "reason": "..."}},
  "Format": {{"score": 1, "reason": "..."}}
}}"""

    total = len(subset)
    for idx, row in enumerate(subset.itertuples(), start=1):
        if (row.version, row.topic) in existing:
            continue
        print(f"[{idx}/{total}] Judging {row.version} | {row.topic}...")
        prompt = judge_template.format(
            topic=row.topic, rubric=RUBRIC_TEXT, output=row.output
        )
        raw = call_llm(client, prompt, temperature=0.0)
        # Strip fences if judge accidentally included them
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
        parsed = json.loads(cleaned)

        scores = [
            parsed["Correctness"]["score"],
            parsed["One_Correct_Option_And_Distractors"]["score"],
            parsed["Clarity"]["score"],
            parsed["Difficulty_Match"]["score"],
            parsed["Format"]["score"],
        ]
        rows.append(
            {
                "version": row.version,
                "topic": row.topic,
                "run": 1,
                "correctness": parsed["Correctness"]["score"],
                "correctness_reason": parsed["Correctness"]["reason"],
                "distractors": parsed["One_Correct_Option_And_Distractors"]["score"],
                "distractors_reason": parsed["One_Correct_Option_And_Distractors"]["reason"],
                "clarity": parsed["Clarity"]["score"],
                "clarity_reason": parsed["Clarity"]["reason"],
                "difficulty_match": parsed["Difficulty_Match"]["score"],
                "difficulty_match_reason": parsed["Difficulty_Match"]["reason"],
                "format": parsed["Format"]["score"],
                "format_reason": parsed["Format"]["reason"],
                "avg_judge_score": round(sum(scores) / 5.0, 2),
            }
        )
        pd.DataFrame(rows).to_csv(JUDGE_CSV, index=False, encoding="utf-8")
        time.sleep(SLEEP_SECONDS)

    judge_df = pd.read_csv(JUDGE_CSV)
    print(f"Saved {len(judge_df)} judge evaluations to {JUDGE_CSV.name}.")
    return judge_df


def run_analysis() -> None:
    """Task 5: Compute summary table, consistency, human vs judge diff, and bar chart."""
    check_df = pd.read_csv(AUTO_CHECK_CSV)
    judge_df = pd.read_csv(JUDGE_CSV)
    human_df = pd.read_csv(HUMAN_CSV)

    # Consistency across 3 runs: % of topics where all 3 runs have the same auto-check result (all pass)
    topic_consistency = (
        check_df.groupby(["version", "topic"])["all_passed"]
        .agg(lambda s: 1.0 if s.all() else 0.0)
        .groupby("version")
        .mean()
        * 100
    )

    auto_pass = check_df.groupby("version")["all_passed"].mean() * 100
    avg_human = human_df.groupby("version")["avg_human_score"].mean()
    avg_judge = judge_df.groupby("version")["avg_judge_score"].mean()

    summary = pd.DataFrame(
        {
            "Auto-check pass rate (%)": auto_pass.round(1),
            "Avg human score (/5)": avg_human.round(2),
            "Avg judge score (/5)": avg_judge.round(2),
            "Consistency across 3 runs (%)": topic_consistency.round(1),
        }
    ).reindex(VERSIONS)

    print("\n=== Task 5: Summary Results Table ===")
    print(summary.to_string())

    merged = pd.merge(
        human_df[["version", "topic", "avg_human_score"]],
        judge_df[["version", "topic", "avg_judge_score"]],
        on=["version", "topic"],
    )
    merged["abs_diff"] = (merged["avg_human_score"] - merged["avg_judge_score"]).abs()
    gt_1 = merged[merged["abs_diff"] > 1.0]
    print(f"\nOutputs differing by > 1.0 point (Human vs Judge): {len(gt_1)} / {len(merged)}")
    if not gt_1.empty:
        print(gt_1.to_string(index=False))

    # Plot bar chart of average human & judge scores per version
    ax = summary[["Avg human score (/5)", "Avg judge score (/5)"]].plot(
        kind="bar", figsize=(8, 5), rot=0, ylim=(0, 5.5), color=["#2563eb", "#f59e0b"]
    )
    ax.set_title("CampusBot Quiz Generator: Average Rubric Score by Prompt Version")
    ax.set_xlabel("Prompt Version")
    ax.set_ylabel("Average Score (1–5)")
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    for container in ax.containers:
        ax.bar_label(container, fmt="%.2f", padding=3, fontsize=9)
    plt.tight_layout()
    plt.savefig(CHART_PATH, dpi=150)
    print(f"Saved bar chart to {CHART_PATH.name}.")


def main() -> None:
    parser = argparse.ArgumentParser(description="LAB 10 Prompt Engineering Pipeline")
    parser.add_argument(
        "step",
        choices=["generate", "check", "judge", "analyze"],
        help="Pipeline step to run",
    )
    args = parser.parse_args()

    if args.step == "generate":
        run_generations()
    elif args.step == "check":
        run_auto_checks()
    elif args.step == "judge":
        run_judge()
    elif args.step == "analyze":
        run_analysis()


if __name__ == "__main__":
    main()
