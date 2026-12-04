# BDA403-6N – Agentic AI

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![OpenAI SDK](https://img.shields.io/badge/OpenAI-SDK-412991?logo=openai&logoColor=white)](https://platform.openai.com/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Semantic Kernel](https://img.shields.io/badge/Microsoft-Semantic_Kernel-5C2D91?logo=microsoft&logoColor=white)](https://learn.microsoft.com/en-us/semantic-kernel/)
[![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-F37626?logo=jupyter&logoColor=white)](https://jupyter.org/)

**Course:** B.Sc. Data Science — Introduction to AI Agents and Large Language Models (`BDA403-6N`)  
**Author:** Vaibhav (`Vaibhav007-star`)

---

## Repository Structure

```text
BDA403-6N-Agentic-AI/
├── LAB-1/          # Lab 1: Building a Custom GPT Assistant with a Persona and Instructions
├── LAB-2/          # Lab 2: OpenAI API Integration with Python for Chat Completions
├── LAB-3/          # Lab 3: Crop Yield & Soil Nutrient Analytics REST API (FastAPI + OpenAPI)
├── LAB-4/          # Lab 4: Microsoft Semantic Kernel Service Wrapper with Function Chains
├── .gitignore
└── README.md
```

---

## Lab Experiments

### [Lab 1: Building a Custom GPT Assistant with a Persona and Instructions](./LAB-1/README.md)
- **Objective:** Design, configure, test, evaluate, and refine a Custom GPT Assistant (`AgriMitra`) for a real-world application with well-defined persona, objectives, instructions, constraints, and expected output format.
- **Deliverables:** Python implementation (`personas.py`, `assistant.py`, `app.py`, `cli.py`), Jupyter Notebook (`Lab1_Custom_GPT_Assistant.ipynb`), GPT configuration instructions (`GPT_CONFIGURATION.md`), 5-prompt evaluation & instruction refinement log (`EVALUATION_AND_REFINEMENT.md`), automated tests (`tests/test_assistant.py`), and output screenshots (`screenshots/`).

### [Lab 2: OpenAI API Integration with Python for Chat Completions](./LAB-2/README.md)
- **Objective:** Implement a Python AI assistant using the `openai` SDK with secure credential handling (Colab Secrets & `.env`), single-turn & multi-turn conversations, bounded conversational memory, and structured exception handling.
- **Deliverables:** `config.py`, `chat_assistant.py`, `cli.py`, `demo_queries.py`, `Lab2_OpenAI_Chat_Completions.ipynb`, `TEST_RESULTS.md`, `tests/test_lab2.py`, and output screenshots.

### [Lab 3: Crop Yield & Soil Nutrient Analytics API (FastAPI & OpenAPI)](./LAB-3/README.md)
- **Objective:** Build a RESTful data-science microservice using **FastAPI**, **Pandas**, and **Pydantic** for crop yield statistics, soil health scoring, and statistical outlier detection, with exported OpenAPI specifications (`/openapi.json`, `/docs`, `/redoc`).
- **Deliverables:** `main.py`, `openapi.json`, `data/crop_soil_data.csv`, `crop_analysis_exploration.ipynb`, `reflection.md`, `requirements.txt`, and output screenshots (`screenshots/`).

### [Lab 4: Semantic Kernel Service Wrapper with Function Chains](./LAB-4/README.md)
- **Objective:** Build a modular **Microsoft Semantic Kernel** service wrapper in Python that registers reusable `@kernel_function` data-science plugins and orchestrates them into automated sequential function chains for retail sales & revenue intelligence.
- **Deliverables:** `service_wrapper.py`, `main.py`, `plugins/`, `data/`, `outputs/`, `retail_sales_pipeline_demo.ipynb`, `reflection.md`, `requirements.txt`, and output screenshots (`screenshots/`).

---

## Security & Academic Integrity
- No API keys, tokens, or secrets are stored in this repository. All credentials are loaded via environment variables (`.env`, excluded via `.gitignore`) or Google Colab Secrets.
- All code is documented, modular, and tested.
