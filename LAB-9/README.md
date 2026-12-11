# Lab 9: CampusBot RAG System with LangChain & ChromaDB

**Course:** BDA403-6N Agentic AI | **Class:** 6BDA

CampusBot is a Retrieval-Augmented Generation (RAG) assistant that answers student questions strictly from official campus documents, cites the source file and page number, and refuses to guess when the answer is not in the documents.

---

## Architecture & Pipeline Diagram

```mermaid
flowchart LR
    A["PDF Documents (docs/)"] --> B["PyPDFLoader"]
    B --> C["RecursiveCharacterTextSplitter (800/100)"]
    C --> D["HuggingFace Embeddings (all-MiniLM-L6-v2)"]
    D --> E["ChromaDB Vector Store (./chroma_db)"]
    Q["Student Question"] --> F["Retriever (k=4)"]
    E --> F
    F --> G["Grounded Prompt + Context"]
    G --> H["ChatGroq (openai/gpt-oss-20b)"]
    H --> I["StrOutputParser -> Cited Answer / Fallback"]
```

---

## Setup & Execution

1. Create `.env` from `.env.example` and add your Groq API key:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```
2. Install dependencies:
   ```bash
   pip install langchain langchain-community langchain-text-splitters langchain-chroma langchain-huggingface sentence-transformers langchain-groq pypdf python-dotenv
   ```
3. Run the script or open the Jupyter notebook:
   ```bash
   python lab9_rag.py
   # or open lab9_rag.ipynb in Jupyter / VS Code
   ```

---

## Documents Used (`docs/`, 22 Pages Total)

| File | Pages | Topic |
| :--- | :---: | :--- |
| `student_handbook.pdf` | 6 | Calendar, library, ID card, hostel/Wi-Fi, health center, clubs, conduct |
| `academic_regulations.pdf` | 6 | Attendance, grading, CIE/ESE weightage, re-evaluation, probation, plagiarism |
| `course_syllabus_bda403.pdf` | 5 | BDA403-6N Agentic AI prerequisites, modules, lab evaluation, textbooks |
| `placement_policy.pdf` | 5 | Placement eligibility, Dream Offer rule, internship/PPO, offer acceptance |

---

## Task 4: Evaluation Results (10 Questions)

| # | Question | Expected Answer | RAG Answer | Source Cited | Correct? |
| :-: | :--- | :--- | :--- | :--- | :---: |
| 1 | What is the minimum attendance required to sit for end-semester exams? | 75% attendance | The minimum attendance required to sit for end-semester examinations is **75%** (lectures and labs combined). | `academic_regulations.pdf`, Page 1 | Y |
| 2 | What is the fee for replacing a lost Student ID card? | INR 300 | The fee for replacing a lost Student ID card is INR 300. | `student_handbook.pdf`, Page 2 | Y |
| 3 | How many devices can a student register on the EduCampus Wi-Fi simultaneously? | Maximum of 3 devices | A student can register up to **3 devices simultaneously** on the EduCampus Wi-Fi. | `student_handbook.pdf`, Page 3 | Y |
| 4 | What is the weightage of CIE and ESE in theory courses? | 40% CIE and 60% ESE | CIE carries 40% weightage and ESE carries 60% weightage in theory courses. | `academic_regulations.pdf`, Page 3 | Y |
| 5 | What is the minimum CGPA required for campus placement registration? | 6.50 CGPA with zero active backlogs | The minimum CGPA required for campus placement registration is **6.50**. | `placement_policy.pdf`, Page 1 | Y |
| 6 | Within how many hours must a student accept or reject a job offer? | 48 hours | The student must accept or reject a job offer within **48 hours**. | `placement_policy.pdf`, Page 5 | Y |
| 7 | What are the prerequisites for the BDA403-6N Agentic AI course? | BDA301 (Machine Learning) and foundational Python Programming | Completion of BDA301 (Machine Learning) and foundational Python Programming. | `course_syllabus_bda403.pdf`, Page 1 | Y |
| 8 | What is the annual tuition fee for the B.Tech Data Science program? | I could not find this in the documents | I could not find this in the documents | N/A | Y |
| 9 | Who is the current Vice Chancellor of the university? | I could not find this in the documents | I could not find this in the documents | N/A | Y |
| 10 | What is the menu for Friday lunch in the campus cafeteria? | I could not find this in the documents | I could not find this in the documents | N/A | Y |

**Task 4 Accuracy:** **10 / 10 (100%)**

### Comparison: LLM Without RAG vs. With RAG (2 Questions)

| Question | LLM Without RAG | LLM With RAG |
| :--- | :--- | :--- |
| What is the fee for replacing a lost Student ID card at our university? | *"I'm not sure which university you're referring to. The replacement fee for a lost Student ID card can vary widely from one institution to another..."* | *"The fee for replacing a lost Student ID card is **INR 300** (Source: student_handbook.pdf, Page: 2)."* |
| What is the minimum CGPA required for campus placement registration? | *"I'm not sure which college or university you're referring to. Minimum CGPA requirements for campus-placement registration vary widely..."* | *"The minimum CGPA required for campus placement registration is **6.50**. (Source: placement_policy.pdf, Page: 1)"* |

---

## Task 5: Retrieval Experiments

| Experiment Setting | Total Chunks | Correct Answers | Accuracy |
| :--- | :---: | :---: | :---: |
| Baseline (`chunk_size=800`, `k=4`, `similarity`) | 22 | 10 / 10 | 100% |
| Smaller Chunks (`chunk_size=400`, `k=4`, `similarity`) | 39 | 9 / 10 | 90% |
| Larger Chunks (`chunk_size=1500`, `k=4`, `similarity`) | 22 | 9 / 10 | 90% |
| Low `k` (`chunk_size=800`, `k=2`, `similarity`) | 22 | 9 / 10 | 90% |
| High `k` (`chunk_size=800`, `k=8`, `similarity`) | 22 | 9 / 10 | 90% |
| MMR Search (`chunk_size=800`, `k=4`, `mmr`) | 22 | 10 / 10 | 100% |

### Analysis & Conclusion (165 words)

The **Baseline (`chunk_size=800`, `k=4`, `similarity`)** and **MMR Search (`chunk_size=800`, `k=4`, `mmr`)** settings performed best, both achieving **10/10 (100%)** accuracy. Because each PDF page in our corpus is roughly 550–750 characters, `chunk_size=800` preserves every policy section as a single, self-contained semantic unit without splitting sentences or headings across boundaries.

When `chunk_size` was reduced to **400** (producing 39 chunks), accuracy dropped to **90%** because key facts and their surrounding section context were split across multiple fragments, occasionally causing the retriever to miss a complete answer within the top-4 results. Similarly, lowering **`k` to 2** reduced recall when two policy sections shared similar keywords (such as attendance and placement eligibility). Increasing **`k` to 8** also scored **90%**, as adding extra low-relevance chunks introduced noise into the prompt context. **MMR (`k=4`)** matched the baseline's 100% accuracy while promoting diversity across retrieved documents, making `chunk_size=800` with `k=4` (similarity or MMR) the optimal configuration for CampusBot.
