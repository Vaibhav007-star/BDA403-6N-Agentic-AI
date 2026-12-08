# Lab 5: Smart Agriculture Multi-Agent System (AutoGen Group Chat)

A collaborative multi-agent AI system built with **Microsoft AutoGen (`autogen-agentchat`)** and **Groq Free-Tier LLM API** (`llama-3.3-70b-versatile`) for real-world agricultural decision support.

---

## 1. Problem Statement
Small and medium-scale farmers often struggle to interpret raw soil health metrics, erratic weather patterns, and crop-specific risks together. This system uses **three specialized AI agents** collaborating in an AutoGen **Group Chat** to analyze farm data, critique unsustainable crop choices, and produce a prioritized, farmer-friendly action plan.

---

## 2. Multi-Agent Architecture

```mermaid
flowchart LR
    U["Farmer / User Query"] --> V{"Input Validator<br/>& Error Handler"}
    V -- Invalid --> E["Graceful Error Message"]
    V -- Valid --> GC["RoundRobinGroupChat<br/>(Max 9 messages | TERMINATE)"]
    GC --> A1["1. AgriDataAnalyst<br/>Soil, NPK, pH, Moisture & Weather"]
    A1 --> A2["2. AgronomyAdvisor<br/>Crop Suitability, Pest & Remediation"]
    A2 --> A3["3. FarmActionRecommender<br/>Consolidated Action Plan + TERMINATE"]
    A3 --> OUT["Final Report & Saved Logs"]
```

---

## 3. Agent Roles
See [AGENT_PERSONAS.md](AGENT_PERSONAS.md) for full system instructions:
1. **`AgriDataAnalyst`**: Interprets soil pH, NPK, moisture, salinity, and weather metrics.
2. **`AgronomyAdvisor`**: Evaluates crop suitability, pest/disease risks, and critiques unsustainable plans.
3. **`FarmActionRecommender`**: Synthesizes a practical, prioritized farm action plan and ends with `TERMINATE`.

---

## 4. Installation & Configuration

### Prerequisites
- Python 3.10+
- A free Groq API key from [console.groq.com/keys](https://console.groq.com/keys)

### Setup
1. **Clone the repository and navigate to `LAB-5`:**
   ```bash
   git clone <your-repo-url>
   cd LAB-5
   ```
2. **Install dependencies:**
   ```bash
   python -m pip install -r requirements.txt
   ```
3. **Configure your Groq API key:**
   - Copy `.env.example` to `.env`:
     ```bash
     cp .env.example .env
     ```
   - Edit `.env` and set:
     ```env
     GROQ_API_KEY=gsk_your_actual_key_here
     GROQ_MODEL=llama-3.3-70b-versatile
     ```
   *(If running in Google Colab, store `GROQ_API_KEY` in **Colab Secrets**.)*

---

## 5. Execution Instructions
Open and run `smart_agriculture_autogen.ipynb` in Jupyter / VS Code / Google Colab, or execute it headlessly with `nbclient`:
```bash
python -c "import nbformat; from nbclient import NotebookClient; nb = nbformat.read('smart_agriculture_autogen.ipynb', as_version=4); NotebookClient(nb).execute(); nbformat.write(nb, 'smart_agriculture_autogen.ipynb')"
```
All group chat logs are automatically saved in the `logs/` directory.

---

## 6. Repository Files
- `smart_agriculture_autogen.ipynb` — Main executable Jupyter Notebook (implementation + 5 test cases)
- `requirements.txt` — Python dependencies
- `.env.example` — Environment variable template
- `.gitignore` — Excludes `.env` and cache files
- `AGENT_PERSONAS.md` — Detailed agent personas & system prompts
- `TESTING_AND_REFLECTION.md` — Test case matrix & reflective learning answers
- `logs/` — Saved group chat conversation logs (generated on run)
