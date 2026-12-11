# 2‑Week Placement Sprint for Riya  
**Target Role:** Junior Data Analyst  
**Goal:** Close the high‑priority skill gaps (Advanced SQL & Python‑based data analysis) and acquire functional competence in the medium‑priority areas (Dashboarding, Advanced Excel, Statistics & Communication). The plan is designed for ~4‑5 hours of focused study + practice each day.

---

## Overview of the 14‑Day Schedule  

| Day | Primary Focus | Hands‑On Exercise (≈30‑45 min) | Key Resources |
|-----|---------------|--------------------------------|----------------|
| 1 | **SQL Foundations & Basic Joins** | Write queries using `INNER` and `LEFT` joins on the *Chinook* sample database (list all customers with their total order amount). | Mode SQL Tutorial – “SQL for Data Analysts” (Chapters 1‑3) |
| 2 | **Advanced Joins, CTEs** | Create a CTE to compute monthly sales per customer, then join to the `Employee` table to show sales by employee. | Mode SQL – “Common Table Expressions” + LeetCode “SQL 180 – Join and CTE” |
| 3 | **Window Functions & Complex Aggregations** | Use `ROW_NUMBER()` to rank products by revenue, and a `ROLLUP` to get subtotals per category. | Mode SQL – “Window Functions”; SQLZoo “Advanced Aggregations” |
| 4 | **SQL Practice Marathon** | Solve 12 mixed‑difficulty problems (joins, window, CTE, GROUPING SETS) on **HackerRank – SQL**. | HackerRank “SQL” practice set (selected 12 problems) |
| 5 | **Python & Pandas – Getting Started** | Load a CSV (`sales_data.csv`) into a DataFrame, inspect shape, data types, and preview first rows. | Kaggle “Python for Data Science” (Intro notebook) |
| 6 | **Data Cleaning with Pandas** | Identify & impute missing values, convert columns to proper dtypes, and remove duplicates. | Pandas documentation – “Missing Data” + Real‑World Data Cleaning tutorial (DataCamp) |
| 7 | **Pandas Transformations – Groupby, Merge, Pivot** | Perform a `groupby` to compute monthly revenue, merge with a `customers` DataFrame, and create a pivot table of revenue by region & product line. | “Pandas Essentials” – DataCamp (Lesson 4‑5) |
| 8 | **NumPy Vectorised Operations** | Use NumPy arrays to calculate Z‑scores for a numeric column and add the result back to the DataFrame. | NumPy Quickstart – “Array Operations” |
| 9 | **Mini‑Project: End‑to‑End Analysis** | **Task:** Load `sales_data.csv`, clean it, compute key KPIs (total sales, average order value, top‑5 products), and export a summary CSV. | Combine resources from Days 5‑8; use Jupyter Notebook |
| 10 | **Dashboarding – Power BI (or Tableau) – Data Connection** | Connect Power BI Desktop to the cleaned CSV, create a simple table visual and a bar chart of sales by month. | Microsoft Power BI Guided Learning – “Get data & transform” |
| 11 | **Dashboarding – Interactive KPI Dashboard** | Build a 4‑visual dashboard (sales trend line, region slicer, product bar, KPI cards). Add tooltips & publish to Power BI Service (free). | Power BI – “Create a dashboard” video (YouTube) |
| 12 | **Advanced Excel – PivotTables, XLOOKUP, Power Query** | Using the same CSV, create a PivotTable report of sales by region & month, replace a VLOOKUP with XLOOKUP, and import the file via Power Query. | ExcelJet – “PivotTable tutorial”; Microsoft Learn – “Power Query basics” |
| 13 | **Statistics Fundamentals & Storytelling** | Conduct a simple A/B test on two marketing campaigns (use synthetic data), calculate mean, std, t‑test, and write a 2‑minute slide explaining the result. | “Statistics for Data Analysts” cheat‑sheet (Khan Academy PDF) |
| 14 | **Mock Interview Day** – Technical + Behavioral | **Technical:** 30‑min timed SQL & Pandas coding test (use LeetCode & a Jupyter notebook). <br>**Behavioral:** Record a 5‑min “STAR” story about the A/B test (from Day 13) and a dashboard delivery (Day 11). Review recordings and note improvement points. | “Data Analyst Interview Questions” – Glassdoor; “STAR Method” guide (MindTools) |

---

## Detailed Day‑by‑Day Plan  

### Day 1 – SQL Foundations & Basic Joins  
- **Learning (1 h):** Review SELECT, WHERE, GROUP BY, ORDER BY. Study `INNER` & `LEFT` join syntax.  
- **Practice (30 min):** Write the query described in the table above.  
- **Reflection (15 min):** Note any syntax issues; create a cheat‑sheet of join types.  

### Day 2 – Advanced Joins & CTEs  
- **Learning (1 h):** RIGHT/FULL joins, introduction to CTEs (`WITH` clause).  
- **Practice (30 min):** CTE‑based monthly sales query.  
- **Reflection (15 min):** Summarise when to prefer a CTE vs sub‑query.  

### Day 3 – Window Functions & Complex Aggregations  
- **Learning (1 h):** `ROW_NUMBER()`, `RANK()`, `OVER (PARTITION BY…)`, `ROLLUP`, `GROUPING SETS`.  
- **Practice (30 min):** Ranking products & subtotal query.  
- **Reflection (15 min):** Write down 3 real‑world scenarios for each window function.  

### Day 4 – SQL Practice Marathon  
- **Warm‑up (15 min):** Review cheat‑sheet.  
- **Practice (2 h):** Solve 12 curated problems (mix of joins, CTEs, windows).  
- **Review (30 min):** Compare solutions; identify patterns of mistakes.  

### Day 5 – Python & Pandas – Getting Started  
- **Setup (15 min):** Install Anaconda, launch Jupyter.  
- **Learning (45 min):** Pandas DataFrame basics, `read_csv`, `head()`, `info()`.  
- **Exercise (30 min):** Load `sales_data.csv` and print summary stats.  

### Day 6 – Data Cleaning with Pandas  
- **Learning (45 min):** Handling missing values (`fillna`, `dropna`), dtype conversion, duplicate removal.  
- **Exercise (30 min):** Clean the dataset; create a “cleaned_sales.csv”.  

### Day 7 – Transformations – Groupby, Merge, Pivot  
- **Learning (45 min):** `groupby` aggregation, `merge` (inner/left), `pivot_table`.  
- **Exercise (30 min):** Compute monthly revenue per region; produce a pivot table.  

### Day 8 – NumPy Vectorised Operations  
- **Learning (30 min):** Arrays, broadcasting, basic statistical functions.  
- **Exercise (30 min):** Compute Z‑scores for `order_amount` and add as a new column.  

### Day 9 – Mini‑Project: End‑to‑End Analysis  
- **Goal (4 h total):**  
  1. Load & clean data (reuse Days 5‑6).  
  2. Perform analysis (groupby, pivot, NumPy stats).  
  3. Visualise top‑5 products using `matplotlib`/`seaborn`.  
  4. Export a “summary_report.csv”.  
- **Deliverable:** Jupyter notebook with markdown explanations.  

### Day 10 – Dashboarding – Power BI Data Connection  
- **Learning (45 min):** Power BI Desktop UI, “Get Data”, basic transformations.  
- **Exercise (45 min):** Import `cleaned_sales.csv`, create a table visual & a line chart of sales over time.  

### Day 11 – Dashboarding – Interactive KPI Dashboard  
- **Learning (30 min):** Slicers, drill‑through, KPI cards, publishing.  
- **Exercise (1 h 30 min):** Build a 4‑visual dashboard (sales trend, region slicer, product bar, KPI cards). Publish to Power BI Service and generate a share link.  

### Day 12 – Advanced Excel – PivotTables, XLOOKUP, Power Query  
- **Learning (45 min):** PivotTable creation, XLOOKUP syntax, Power Query import steps.  
- **Exercise (45 min):** Replicate the KPI report from Power BI in Excel using a PivotTable; replace any VLOOKUP with XLOOKUP; load data via Power Query.  

### Day 13 – Statistics & Storytelling  
- **Learning (45 min):** Descriptive stats, hypothesis testing (t‑test), confidence intervals.  
- **Exercise (45 min):** Simulate two campaign groups (n = 50 each), compute means, run a two‑sample t‑test in Python (`scipy.stats.ttest_ind`).  
- **Communication (30 min):** Draft a 2‑minute slide (PowerPoint) narrating the test outcome; record a short video explaining it in plain language.  

### Day 14 – Mock Interview Day  
| Segment | Duration | Activity |
|---------|----------|----------|
| **Technical Warm‑up** | 30 min | Timed SQL test (5 questions) – use a mock interview platform or LeetCode “Data Analyst” set. |
| **Python Coding** | 30 min | Solve a Pandas case‑study (e.g., “Calculate churn rate per month”). |
| **Behavioral – STAR** | 30 min | Record two stories: (a) the A/B test (Day 13) and (b) delivering the Power BI dashboard (Day 11). |
| **Feedback Loop** | 30 min | Review recordings, note strengths & improvement points; fill a self‑assessment checklist. |
| **Final Review** | 30 min | Quick glance at cheat‑sheets for SQL joins, window functions, Pandas methods, and statistics formulas. |

---

## How to Use This Plan  

1. **Stick to the daily time blocks** – treat each “Learning” segment as a focused study session; the “Exercise” solidifies the concept.  
2. **Document progress** – keep a simple log (date, topic, completed exercise, any blockers). This will be invaluable for the mock interview debrief.  
3. **Leverage the same dataset** (`sales_data.csv`) across SQL, Python, Power BI, and Excel to reinforce data‑context continuity.  
4. **Mock interview preparation** – on Day 14, simulate a real interview environment: no notes, timed, and record yourself. Review with a peer or mentor if possible.  

---

### Quick Reference Cheat‑Sheets (keep handy)

| Topic | Link |
|-------|------|
| SQL Joins & CTEs | https://mode.com/sql-tutorial/ |
| Window Functions | https://www.sqlshack.com/sql-window-functions/ |
| Pandas Cheat Sheet | https://pandas.pydata.org/Pandas_Cheat_Sheet.pdf |
| NumPy Quick Reference | https://numpy.org/doc/stable/user/quickstart.html |
| Power BI Desktop Basics | https://learn.microsoft.com/en-us/power-bi/fundamentals/desktop-getting-started |
| Excel PivotTable Guide | https://exceljet.net/pivot-table |
| Statistics for Data Analysts | https://www.khanacademy.org/math/statistics-probability |
| STAR Interview Method | https://www.mindtools.com/pages/article/newCDV_89.htm |

---

**End of Plan** – Follow it diligently, and Riya will be ready to demonstrate the core technical abilities and communication polish that junior data‑analyst recruiters expect. Good luck! 🚀