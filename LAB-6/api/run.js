const GROQ_URL = "https://api.groq.com/openai/v1/chat/completions";
const MODEL = "openai/gpt-oss-120b";

async function callGroq(apiKey, systemPrompt, userPrompt) {
  const res = await fetch(GROQ_URL, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${apiKey}`,
    },
    body: JSON.stringify({
      model: MODEL,
      temperature: 0.3,
      messages: [
        { role: "system", content: systemPrompt },
        { role: "user", content: userPrompt },
      ],
    }),
  });

  const data = await res.json();
  if (!res.ok) {
    throw new Error(data?.error?.message || `Groq API error (${res.status})`);
  }

  return {
    content: data.choices?.[0]?.message?.content || "",
    usage: data.usage || { prompt_tokens: 0, completion_tokens: 0, total_tokens: 0 },
  };
}

function addUsage(acc, u) {
  acc.prompt_tokens += u.prompt_tokens || 0;
  acc.completion_tokens += u.completion_tokens || 0;
  acc.total_tokens += u.total_tokens || 0;
}

export default async function handler(req, res) {
  if (req.method !== "POST") {
    return res.status(405).json({ error: "Method not allowed. Use POST." });
  }

  const apiKey = process.env.GROQ_API_KEY;
  if (!apiKey) {
    return res.status(500).json({ error: "GROQ_API_KEY is not configured on the server." });
  }

  try {
    const { mode = "sequential", job_post = "", profile = "" } = req.body || {};
    if (!job_post.trim() || !profile.trim()) {
      return res.status(400).json({ error: "Both job_post and profile are required." });
    }

    const start = Date.now();
    const totalUsage = { prompt_tokens: 0, completion_tokens: 0, total_tokens: 0 };
    const trace = [];

    if (mode === "hierarchical") {
      // Manager kickoff
      const mgr1 = await callGroq(
        apiKey,
        "You are the Placement Officer (manager). Delegate concisely to the Job Market Analyst.",
        `Review this job description and write a 2-sentence delegation instruction for the Job Market Analyst:\n\n${job_post}`
      );
      addUsage(totalUsage, mgr1.usage);
      trace.push({ agent: "Placement Officer (Manager)", task: "Delegate Skill Extraction", output: mgr1.content });
    }

    // 1. Job Market Analyst
    const analyst = await callGroq(
      apiKey,
      "You are a Job Market Analyst. Extract the 5 most important technical and analytical skills from the Data Analyst job description, each with a 1-sentence justification.",
      `Job Description:\n${job_post}`
    );
    addUsage(totalUsage, analyst.usage);
    trace.push({ agent: "Job Market Analyst", task: "Extract Top 5 Skills", output: analyst.content });

    if (mode === "hierarchical") {
      const mgr2 = await callGroq(
        apiKey,
        "You are the Placement Officer (manager). Review the analyst's skills and delegate to the Skill Gap Advisor.",
        `Analyst Output:\n${analyst.content}\n\nWrite a 2-sentence review and delegation instruction for the Skill Gap Advisor.`
      );
      addUsage(totalUsage, mgr2.usage);
      trace.push({ agent: "Placement Officer (Manager)", task: "Review & Delegate Gap Analysis", output: mgr2.content });
    }

    // 2. Skill Gap Advisor
    const advisor = await callGroq(
      apiKey,
      "You are a Skill Gap Advisor. Compare the top 5 required skills against the candidate's profile and rank her skill gaps by priority (High, Medium, Low).",
      `Top 5 Required Skills:\n${analyst.content}\n\nCandidate Profile:\n${profile}`
    );
    addUsage(totalUsage, advisor.usage);
    trace.push({ agent: "Skill Gap Advisor", task: "Prioritize Skill Gaps", output: advisor.content });

    if (mode === "hierarchical") {
      const mgr3 = await callGroq(
        apiKey,
        "You are the Placement Officer (manager). Review the gap analysis and delegate to the Study Plan Coach.",
        `Skill Gap Analysis:\n${advisor.content}\n\nWrite a 2-sentence review and delegation instruction for the Study Plan Coach.`
      );
      addUsage(totalUsage, mgr3.usage);
      trace.push({ agent: "Placement Officer (Manager)", task: "Review & Delegate Study Plan", output: mgr3.content });
    }

    // 3. Study Plan Coach
    const coach = await callGroq(
      apiKey,
      "You are a Study Plan Coach. Create a practical, day-wise 2-week (Day 1 to Day 14) placement preparation plan in clean Markdown with daily focus topics, a hands-on exercise, and mock interview prep on the final days.",
      `Prioritized Skill Gaps:\n${advisor.content}\n\nCandidate Profile:\n${profile}`
    );
    addUsage(totalUsage, coach.usage);
    trace.push({ agent: "Study Plan Coach", task: "Generate 14-Day Study Plan", output: coach.content });

    const elapsedSeconds = Number(((Date.now() - start) / 1000).toFixed(2));

    return res.status(200).json({
      mode,
      model: `groq/${MODEL}`,
      elapsed_seconds: elapsedSeconds,
      usage_metrics: totalUsage,
      trace,
      final_plan: coach.content,
    });
  } catch (err) {
    return res.status(500).json({ error: err.message || "Unexpected server error" });
  }
}
