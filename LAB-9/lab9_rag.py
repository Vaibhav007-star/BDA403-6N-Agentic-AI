"""
LAB 9: Building a RAG System with LangChain and Vector Databases (CampusBot)
Course: BDA403-6N Agentic AI | Class: 6BDA
Adapted for Groq API (ChatGroq) + Local HuggingFace Embeddings + ChromaDB
"""

import json
import os
import shutil
import time
from pathlib import Path

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

# ---------------------------------------------------------------------------
# Configuration & Environment
# ---------------------------------------------------------------------------
load_dotenv()

if not os.getenv("GROQ_API_KEY") or os.getenv("GROQ_API_KEY") == "your_groq_api_key_here":
    raise ValueError("Please set a valid GROQ_API_KEY in your .env file.")

DOCS_DIR = Path("docs")
CHROMA_DIR = Path("chroma_db")
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
GROQ_MODEL = "openai/gpt-oss-20b"

llm = ChatGroq(model=GROQ_MODEL, temperature=0)
embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)


# ---------------------------------------------------------------------------
# Helper Functions
# ---------------------------------------------------------------------------
def load_documents(docs_dir: Path):
    """Load all PDF files from docs_dir and normalize metadata."""
    all_docs = []
    pdf_files = sorted(docs_dir.glob("*.pdf"))
    if not pdf_files:
        raise FileNotFoundError(f"No PDF files found in {docs_dir.resolve()}")

    for pdf_path in pdf_files:
        loader = PyPDFLoader(str(pdf_path))
        pages = loader.load()
        for doc in pages:
            doc.metadata["source"] = pdf_path.name
            doc.metadata["page"] = int(doc.metadata.get("page", 0)) + 1  # 1-indexed
        all_docs.extend(pages)
    return all_docs


def split_documents(docs, chunk_size: int = 800, chunk_overlap: int = 100):
    """Split documents into overlapping text chunks."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
    return splitter.split_documents(docs)


def format_docs(docs):
    """Format retrieved chunks with explicit source file and page metadata."""
    formatted = []
    for d in docs:
        src = d.metadata.get("source", "unknown")
        page = d.metadata.get("page", "?")
        formatted.append(f"[Source: {src}, Page: {page}]\n{d.page_content}")
    return "\n\n---\n\n".join(formatted)


RAG_PROMPT = ChatPromptTemplate.from_template(
    """You are CampusBot, an official university document assistant.
Answer the student's question using ONLY the context provided below.
Rules:
1. Base your answer strictly on the context. Do NOT use outside knowledge or guess.
2. Cite the source file name and page number for every answer, e.g. (Source: filename.pdf, Page: X).
3. If the context does not contain the answer, reply EXACTLY with:
"I could not find this in the documents"

Context:
{context}

Question: {question}

Answer:"""
)


def build_rag_chain(vectorstore, k: int = 4, search_type: str = "similarity"):
    """Build an LCEL RAG chain: retriever -> prompt -> llm -> parser."""
    search_kwargs = {"k": k}
    if search_type == "mmr":
        search_kwargs["fetch_k"] = max(k * 3, 10)
    retriever = vectorstore.as_retriever(
        search_type=search_type,
        search_kwargs=search_kwargs,
    )
    chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | RAG_PROMPT
        | llm
        | StrOutputParser()
    )
    return chain, retriever


# ---------------------------------------------------------------------------
# Test Dataset (Task 4 & Task 5)
# ---------------------------------------------------------------------------
TEST_CASES = [
    # 7 Answerable questions
    {
        "question": "What is the minimum attendance required to sit for end-semester exams?",
        "expected": "75% attendance (with up to 10% medical condonation to 65% with Dean's approval)",
        "keywords": ["75%"],
        "answerable": True,
    },
    {
        "question": "What is the fee for replacing a lost Student ID card?",
        "expected": "INR 300",
        "keywords": ["300"],
        "answerable": True,
    },
    {
        "question": "How many devices can a student register on the EduCampus Wi-Fi simultaneously?",
        "expected": "Maximum of 3 devices",
        "keywords": ["3"],
        "answerable": True,
    },
    {
        "question": "What is the weightage of CIE and ESE in theory courses?",
        "expected": "40% CIE and 60% ESE",
        "keywords": ["40", "60"],
        "answerable": True,
    },
    {
        "question": "What is the minimum CGPA required for campus placement registration?",
        "expected": "6.50 CGPA with zero active backlogs",
        "keywords": ["6.50"],
        "answerable": True,
    },
    {
        "question": "Within how many hours must a student accept or reject a job offer?",
        "expected": "48 hours",
        "keywords": ["48"],
        "answerable": True,
    },
    {
        "question": "What are the prerequisites for the BDA403-6N Agentic AI course?",
        "expected": "BDA301 (Machine Learning) and foundational Python Programming",
        "keywords": ["BDA301", "Python"],
        "answerable": True,
    },
    # 3 Unanswerable questions
    {
        "question": "What is the annual tuition fee for the B.Tech Data Science program?",
        "expected": "I could not find this in the documents",
        "keywords": ["could not find"],
        "answerable": False,
    },
    {
        "question": "Who is the current Vice Chancellor of the university?",
        "expected": "I could not find this in the documents",
        "keywords": ["could not find"],
        "answerable": False,
    },
    {
        "question": "What is the menu for Friday lunch in the campus cafeteria?",
        "expected": "I could not find this in the documents",
        "keywords": ["could not find"],
        "answerable": False,
    },
]


def evaluate_chain(chain, retriever, test_cases):
    """Run all 10 test cases against a RAG chain and score accuracy."""
    rows = []
    correct_count = 0
    for tc in test_cases:
        q = tc["question"]
        docs = retriever.invoke(q)
        sources = ", ".join(
            sorted({f"{d.metadata.get('source')} (p.{d.metadata.get('page')})" for d in docs})
        )
        ans = chain.invoke(q).strip()
        ans_lower = ans.lower()

        if tc["answerable"]:
            is_correct = all(kw.lower() in ans_lower for kw in tc["keywords"])
            # Ensure it didn't falsely refuse
            if "could not find this in the documents" in ans_lower:
                is_correct = False
        else:
            is_correct = "could not find" in ans_lower

        if is_correct:
            correct_count += 1

        rows.append(
            {
                "question": q,
                "expected": tc["expected"],
                "rag_answer": ans.replace("\n", " "),
                "source_cited": sources if tc["answerable"] else "N/A",
                "correct": "Y" if is_correct else "N",
            }
        )
        time.sleep(0.4)  # gentle pacing for Groq rate limit
    return rows, correct_count


def main():
    print("=" * 70)
    print("TASK 1: Load and Split Documents")
    print("=" * 70)
    raw_docs = load_documents(DOCS_DIR)
    chunks = split_documents(raw_docs, chunk_size=800, chunk_overlap=100)
    print(f"Total PDF pages loaded: {len(raw_docs)}")
    print(f"Total chunks created (size=800, overlap=100): {len(chunks)}")
    print("\nSample Chunk [0]:")
    print("Metadata:", chunks[0].metadata)
    print("Content:", chunks[0].page_content[:350], "...\n")

    print("=" * 70)
    print("TASK 2: Embed, Store in Chroma, Persist & Reload")
    print("=" * 70)
    if CHROMA_DIR.exists():
        shutil.rmtree(CHROMA_DIR)

    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=str(CHROMA_DIR),
    )
    print(f"Persisted {vectorstore._collection.count()} vectors to '{CHROMA_DIR}'.")

    # Reload without re-embedding
    reloaded_db = Chroma(
        persist_directory=str(CHROMA_DIR),
        embedding_function=embeddings,
    )
    print(f"Reloaded vector store count: {reloaded_db._collection.count()}")

    query = "What is the minimum attendance required for exams?"
    results = reloaded_db.similarity_search_with_score(query, k=3)
    print(f"\nTop 3 similarity search results for: '{query}'")
    for i, (doc, score) in enumerate(results, 1):
        print(f"  {i}. Score={score:.4f} | Metadata={doc.metadata}")
        print(f"     Snippet: {doc.page_content[:180].replace(chr(10), ' ')}...")

    print("\n" + "=" * 70)
    print("TASK 3 & TASK 4: Build RAG Chain & Evaluate 10 Questions")
    print("=" * 70)
    rag_chain, retriever = build_rag_chain(reloaded_db, k=4, search_type="similarity")
    eval_rows, correct = evaluate_chain(rag_chain, retriever, TEST_CASES)

    for idx, r in enumerate(eval_rows, 1):
        print(f"\nQ{idx}: {r['question']}")
        print(f"  Expected  : {r['expected']}")
        print(f"  RAG Answer: {r['rag_answer']}")
        print(f"  Retrieved : {r['source_cited']}")
        print(f"  Correct?  : {r['correct']}")

    print(f"\nTask 4 Accuracy: {correct} / {len(TEST_CASES)} ({correct * 10}%)")

    # 2 Questions WITHOUT RAG
    print("\n--- Comparison: LLM WITHOUT RAG (2 Questions) ---")
    no_rag_questions = [
        "What is the fee for replacing a lost Student ID card at our university?",
        "What is the minimum CGPA required for campus placement registration?",
    ]
    no_rag_results = []
    for q in no_rag_questions:
        no_rag_ans = llm.invoke(q).content.strip().replace("\n", " ")
        rag_ans = rag_chain.invoke(q).strip().replace("\n", " ")
        no_rag_results.append({"question": q, "no_rag": no_rag_ans, "with_rag": rag_ans})
        print(f"\nQ: {q}")
        print(f"  Without RAG: {no_rag_ans[:220]}...")
        print(f"  With RAG   : {rag_ans}")

    print("\n" + "=" * 70)
    print("TASK 5: Retrieval Experiments")
    print("=" * 70)
    experiments = [
        {"name": "Baseline (chunk=800, k=4, similarity)", "chunk_size": 800, "overlap": 100, "k": 4, "search_type": "similarity"},
        {"name": "Smaller Chunks (chunk=400, k=4, similarity)", "chunk_size": 400, "overlap": 50, "k": 4, "search_type": "similarity"},
        {"name": "Larger Chunks (chunk=1500, k=4, similarity)", "chunk_size": 1500, "overlap": 150, "k": 4, "search_type": "similarity"},
        {"name": "Low k (chunk=800, k=2, similarity)", "chunk_size": 800, "overlap": 100, "k": 2, "search_type": "similarity"},
        {"name": "High k (chunk=800, k=8, similarity)", "chunk_size": 800, "overlap": 100, "k": 8, "search_type": "similarity"},
        {"name": "MMR Search (chunk=800, k=4, mmr)", "chunk_size": 800, "overlap": 100, "k": 4, "search_type": "mmr"},
    ]

    exp_summary = []
    # Reuse baseline result
    exp_summary.append({"setting": experiments[0]["name"], "chunks": len(chunks), "correct": correct, "accuracy": f"{correct}/10 ({correct*10}%)"})

    for idx, exp in enumerate(experiments[1:], 1):
        exp_chunks = split_documents(raw_docs, chunk_size=exp["chunk_size"], chunk_overlap=exp["overlap"])
        exp_db = Chroma.from_documents(
            exp_chunks,
            embeddings,
            collection_name=f"lab9_exp_{idx}",
        )
        exp_chain, exp_ret = build_rag_chain(exp_db, k=exp["k"], search_type=exp["search_type"])
        _, exp_correct = evaluate_chain(exp_chain, exp_ret, TEST_CASES)
        exp_summary.append({
            "setting": exp["name"],
            "chunks": len(exp_chunks),
            "correct": exp_correct,
            "accuracy": f"{exp_correct}/10 ({exp_correct*10}%)",
        })
        print(f"  {exp['name']} -> {exp_correct}/10 ({exp_correct*10}%) [chunks={len(exp_chunks)}]")

    # Save structured output for README & notebook verification
    output_data = {
        "total_pages": len(raw_docs),
        "total_chunks": len(chunks),
        "task4_eval": eval_rows,
        "task4_accuracy": f"{correct}/10",
        "no_rag_comparison": no_rag_results,
        "task5_experiments": exp_summary,
    }
    with open("lab9_results.json", "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=2)
    print("\nSaved detailed results to lab9_results.json")


if __name__ == "__main__":
    main()
