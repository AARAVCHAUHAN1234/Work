# Employee Attrition Analysis (HR Analytics / Education)

An end-to-end, industry-oriented data analytics project modeling a fictional multi-campus education institution group (**2021–2025**). Built with **Python (Pandas, NumPy, Matplotlib, Seaborn, Plotly, scikit-learn)**, **Oracle SQL (Star Schema)**, **Jupyter Notebook**, **Power BI (DAX)**, and **Streamlit**.

> **Ethical & Data Disclaimer:** All records are **100% synthetic** (seed `42`). No real employee data is used. Protected attributes (`gender`, `age`, `marital_status`) are restricted to aggregate fairness monitoring and are never used for individual-level predictions.

---

## 1. Problem Statement & Objectives
Multi-campus education institutions lose faculty and staff through resignations, contract completions, terminations, and retirements. This project turns raw HR records into actionable retention insights by:
1. Generating a reproducible 6-table synthetic HR dataset (~9,000 employees) with controlled anomalies and cleaning it with an auditable quality log.
2. Designing an Oracle SQL star schema (`FACT_EMPLOYMENT`, `FACT_ENGAGEMENT`, `FACT_PERFORMANCE`, and 8 dimension tables) with 12+ analytical queries.
3. Computing 10+ standardized HR KPIs using headcount-based denominators (`(Opening + Closing) / 2`).
4. Delivering an executable Jupyter Notebook, a Streamlit interactive dashboard, and a Power BI DAX specification.

See [problem_statement.md](docs/problem_statement.md) and [SRS.md](docs/SRS.md) for full details.

---

## 2. Project Architecture

```text
Employee-Attrition-Analysis/
├── data/
│   ├── raw/                  # Synthetic raw CSVs with controlled anomalies
│   └── clean/                # Cleaned, referentially intact CSVs (Power BI & app ready)
├── scripts/
│   ├── generate_data.py      # Reproducible synthetic data generator (seed=42)
│   ├── clean_data.py         # 12-step Pandas cleaning & quality logging pipeline
│   └── analyze_data.py       # KPI calculation, 7 charts, & baseline association model
├── sql/
│   ├── oracle_schema.sql     # Oracle 19c/21c Star Schema DDL (3 Facts, 8 Dims)
│   ├── oracle_load.sql       # DIM_DATE population & post-load validation checks
│   ├── oracle_views.sql      # Analytical views (VW_ATTRITION_BY_DEPT, etc.)
│   └── oracle_queries.sql    # 12 analytical queries (CTEs, RANK, LAG, HAVING)
├── notebooks/
│   └── Employee_Attrition_Analysis.ipynb  # End-to-end executed notebook
├── reports/
│   ├── charts/               # 7 publication-grade PNG charts
│   ├── kpis.json             # Standardized KPI outputs
│   ├── data_quality_log.csv  # Auditable issue-by-issue cleaning log
│   └── data_quality_summary.json
├── app/
│   └── streamlit_app.py      # Interactive Streamlit + Plotly dashboard
├── powerbi/
│   ├── measures.dax          # Power BI DAX measure library
│   └── powerbi_setup_guide.md# 3-page layout & Star Schema setup guide
├── docs/
│   ├── problem_statement.md
│   ├── SRS.md
│   ├── dataset_research.md
│   ├── data_generation_logic.md
│   ├── data_dictionary.md & .csv
│   ├── er_diagram.mmd
│   ├── star_schema.md
│   └── insights.md
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 3. Installation & Execution

### Setup
```bash
git clone <repo-url>
cd Employee-Attrition-Analysis
pip install -r requirements.txt
```

### Run the Python Pipeline
```bash
python scripts/generate_data.py   # Generates 6 raw CSVs in data/raw/
python scripts/clean_data.py      # Cleans data into data/clean/ + quality log
python scripts/analyze_data.py    # Computes reports/kpis.json + 7 PNG charts
```

### Execute Jupyter Notebook
```bash
python -m nbconvert --to notebook --execute --inplace notebooks/Employee_Attrition_Analysis.ipynb
```

### Launch Streamlit Dashboard
```bash
streamlit run app/streamlit_app.py
```

### Oracle SQL Execution
1. Connect to Oracle Database 19c/21c via SQL*Plus or SQL Developer.
2. Run `sql/oracle_schema.sql` to create all 11 star-schema tables, constraints, and indexes.
3. Load `data/clean/*.csv` via SQL*Loader or SQL Developer Import Wizard, then run `sql/oracle_load.sql`.
4. Create views with `sql/oracle_views.sql` and run the 12 analytical queries in `sql/oracle_queries.sql`.

### Power BI Setup
Power BI Desktop is not compiled headlessly; follow [powerbi_setup_guide.md](powerbi/powerbi_setup_guide.md) to import `data/clean/*.csv` and paste the DAX measures from [measures.dax](powerbi/measures.dax).

---

## 4. Key Findings & Visuals

- **Mean Annual Attrition Rate:** **8.90%** (rising from **6.27%** in 2021 to **13.24%** in 2025).
- **Highest-Attrition Departments:** **Engineering (38.27%)** and **Sciences (37.83%)**.
- **Overtime Attrition Gap:** **+15.70 pp** (**41.10%** overtime vs. **25.40%** non-overtime).
- **Regretted Attrition:** **43.10%** of reviewed leavers held performance ratings of **4 or 5**.
- **Early Attrition (2021–2024 cohorts):** **13.64%** left within their first year.

### Sample Charts (`reports/charts/`)
- [Annual Attrition Trend](reports/charts/01_attrition_trend_by_year.png)
- [Attrition by Department](reports/charts/02_attrition_by_department.png)
- [Attrition by Job Role](reports/charts/03_attrition_by_job_role.png)
- [Tenure Distribution: Leavers vs. Stayers](reports/charts/04_tenure_distribution_leavers_vs_stayers.png)
- [Exit Reasons Ranking](reports/charts/05_exit_reasons_ranking.png)
- [Overtime & Job Satisfaction](reports/charts/06_overtime_satisfaction_attrition.png)
- [Campus & Compa-Ratio Comparison](reports/charts/07_campus_and_compa_ratio.png)

---

## 5. Limitations & Future Improvements
- **Limitations:** Synthetic data (`seed=42`), associational (non-causal) findings, and protected attributes restricted to aggregate fairness monitoring.
- **Future Improvements:** Add survival analysis (Kaplan-Meier curves), automated CI/CD data-quality tests (`pytest`), and live Oracle DB container integration (`docker-compose`).
