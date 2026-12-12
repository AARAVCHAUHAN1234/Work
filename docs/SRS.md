# Software Requirements Specification (SRS)
## Project: Employee Attrition Analysis (Education Sector HR Analytics)

---

## 1. Introduction

### 1.1 Purpose
This Software Requirements Specification (SRS) defines the functional, non-functional, data, and acceptance requirements for the **Employee Attrition Analysis** system. It serves as the technical blueprint for data generation, data cleaning, Oracle SQL database design, Python analytics, Jupyter reporting, Power BI modeling, and the Streamlit interactive dashboard.

### 1.2 Project Scope
The system models a fictional multi-campus education institution group over a five-year window (**2021–2025**) covering approximately 8,000–10,000 employees across faculty, administrative, technical, student-support, and research roles. It encompasses:
- Reproducible synthetic data generation with controlled data-quality defects.
- Automated Python data cleaning and quality auditing.
- Oracle SQL relational and star-schema implementation with analytical queries and views.
- Python KPI calculation, statistical visualization, and a baseline predictive model (for exploratory explanation only).
- Interactive dashboards in Streamlit and Power BI (via prepared exports, DAX measures, and setup documentation).

### 1.3 Project Objectives
1. Establish a clean, auditable HR data pipeline from raw CSVs to validated analytical tables.
2. Quantify institutional attrition using standardized headcount-based KPIs.
3. Uncover key drivers of voluntary, early, and regretted attrition across departments, campuses, and job roles.
4. Provide self-service filtering and reporting for HR stakeholders and academic evaluators.

### 1.4 Intended Audience
- **HR Managers:** Monitor overall, voluntary, and regretted attrition and design retention interventions.
- **Department Heads & Deans:** Track departmental and manager-level turnover, workload, and promotion stagnation.
- **Academic Administrators:** Evaluate campus-wide staffing stability and seasonal academic-year exit patterns.
- **Students & Academic Evaluators:** Assess end-to-end data engineering, SQL, Python, and BI implementation quality.

---

## 2. Overall Description

### 2.1 User Roles
| Role | Responsibilities & Interactions |
| :--- | :--- |
| **HR Analyst** | Executes data generation, cleaning, SQL queries, and Python scripts; maintains data dictionary and quality logs. |
| **HR Manager** | Uses Streamlit/Power BI dashboards to inspect attrition trends, compa-ratio gaps, exit reasons, and regretted attrition. |
| **Department Head** | Filters dashboards by department, job role, and manager to review team-level turnover and satisfaction. |
| **Evaluator / Reviewer** | Reviews SRS, ER/Star schemas, Jupyter Notebook, code reproducibility, and documented insights. |

### 2.2 System Environment
- **Operating System:** Windows 10/11 (compatible with macOS/Linux via relative paths).
- **Programming & Analytics:** Python 3.10+ (`pandas`, `numpy`, `matplotlib`, `seaborn`, `plotly`, `scikit-learn`, `streamlit`, `jupyter`).
- **Database:** Oracle Database 19c+ / Oracle SQLcl / SQL*Plus.
- **BI & Visualization:** Power BI Desktop (DAX & Star Schema model) and Streamlit web application.

### 2.3 Assumptions, Dependencies, and Constraints
- **Assumptions:** All analysis uses synthetic data; reference date for active employee tenure is `2025-12-31`.
- **Dependencies:** Python packages listed in `requirements.txt`; Oracle Database instance for executing `sql/oracle_*.sql`.
- **Constraints:** No real employee PII may be used; Power BI Desktop is not available in the build environment, so `.pbix` creation is documented with ready-to-import CSVs and `.dax` scripts.

---

## 3. Functional Requirements

| Requirement ID | Description | Priority |
| :--- | :--- | :--- |
| **FR1 (Data Ingestion)** | The system shall generate and ingest six interconnected CSV files (`employees`, `departments`, `job_roles`, `performance_reviews`, `engagement_surveys`, `exit_interviews`) in `data/raw/` using a fixed random seed. | High |
| **FR2 (Data Cleaning)** | `scripts/clean_data.py` shall detect and resolve duplicates, standardize text categories, parse mixed date formats, reconcile `attrition_flag` with `termination_date`/`employment_status`, handle missing `manager_id` and survey scores, validate ranges, and enforce foreign-key integrity. | High |
| **FR3 (Quality Logging)** | The cleaning pipeline shall output `reports/data_quality_log.csv` detailing every issue, rule applied, and row count affected, plus a summary of original vs. cleaned counts. | High |
| **FR4 (Database Storage)** | `sql/oracle_schema.sql` and `sql/oracle_load.sql` shall define and populate an Oracle star schema (`FACT_EMPLOYMENT`, `FACT_ENGAGEMENT`, `FACT_PERFORMANCE`, and 8 dimensions) with PKs, FKs, CHECK constraints, and indexes. | High |
| **FR5 (SQL Analysis)** | `sql/oracle_queries.sql` and `sql/oracle_views.sql` shall provide at least 12 analytical queries and reusable views using `JOIN`, `GROUP BY`, `HAVING`, `CASE WHEN`, CTEs, and window functions (`RANK`, `ROW_NUMBER`, `LAG`). | High |
| **FR6 (KPI Calculation)** | `scripts/analyze_data.py` shall compute all 10+ required KPIs using headcount-based denominators (`(opening + closing) / 2`) and save structured results to `reports/kpis.json`. | High |
| **FR7 (Data Visualization)** | The system shall generate at least 6 clearly labeled, publication-quality charts in `reports/charts/` from cleaned data only. | High |
| **FR8 (Dashboard Filtering)** | `app/streamlit_app.py` and Power BI specifications shall support interactive filtering by hire date range, department, job role, campus/region, employment type, and manager. | High |
| **FR9 (Data Export & Download)** | The Streamlit app shall allow users to download the filtered dataset as CSV; Power BI exports shall be pre-staged in `powerbi/exports/`. | Medium |
| **FR10 (Report Generation)** | A reproducible Jupyter Notebook (`notebooks/Employee_Attrition_Analysis.ipynb`) and `docs/insights.md` shall synthesize methodology, KPIs, visuals, and recommendations. | High |

---

## 4. Non-Functional Requirements

| NFR ID | Requirement | Measurement Method | Expected Standard |
| :--- | :--- | :--- | :--- |
| **NFR1 (Performance)** | Data cleaning and KPI scripts shall execute within reasonable local runtime. | Wall-clock timing via CLI | `clean_data.py` and `analyze_data.py` each complete in $< 30$ seconds for ~9,000 employees. |
| **NFR2 (Reliability)** | Scripts shall handle edge cases (nulls, orphan FKs, invalid dates) without crashing. | Automated execution & exit code check | Zero unhandled exceptions (`exit code 0`) across all scripts. |
| **NFR3 (Data Accuracy)** | Cleaned datasets and KPIs shall reconcile 100% across Python and SQL logic. | Cross-validation checks in `clean_data.py` & `kpis.json` | Zero negative tenures, zero active-with-termination-date conflicts, 100% FK integrity. |
| **NFR4 (Maintainability)** | Code shall be modular, commented, and use relative paths. | Code review | PEP 8 style, helper functions, clear docstrings, no hardcoded absolute paths. |
| **NFR5 (Usability)** | Dashboards and notebooks shall be intuitive for non-technical HR stakeholders. | UI & notebook walkthrough | Clear KPI cards, legends, tooltips, markdown explanations before every notebook cell. |
| **NFR6 (Reproducibility)** | Data generation and modeling shall be deterministic. | Re-running `generate_data.py` with fixed seed | Byte-identical or statistically identical output on repeated runs with `SEED = 42`. |
| **NFR7 (Data Privacy & Ethics)** | Only synthetic data may be used; protected attributes (`gender`, `age`, `marital_status`) are restricted to aggregate fairness monitoring. | Audit of data generator, model features, and UI | Zero real PII; protected attributes excluded from any individual-level risk scoring. |

---

## 5. Data Requirements

The system manages six normalized/star-ready entities:
1. **`employees.csv`**: Core employee profile, department/role/manager links, campus/region, employment type, hire/termination dates, status, income, commute distance, overtime flag, tenure/promotion metrics, and attrition flag.
2. **`departments.csv`**: 10 education-sector departments (`Academic`, `Administrative`, `Support`).
3. **`job_roles.csv`**: 12+ roles across `Faculty`, `Administration`, `Technical`, `Student Support`, and `Research` with `job_level` (1–5) and salary bands.
4. **`performance_reviews.csv`**: Annual performance ratings (1–5), goals achieved %, training hours, and promotion flags for active employment years.
5. **`engagement_surveys.csv`**: Annual survey scores (`job_satisfaction`, `work_life_balance`, `environment_satisfaction`, `manager_relationship` on 1–4 scale; `engagement_score` 0–100).
6. **`exit_interviews.csv`**: Exit date, primary/secondary exit reasons, employer recommendation (`Yes`/`No`), and notice period days for a subset of leavers.

Full field-level types, examples, and validation rules are specified in `docs/data_dictionary.md` and `docs/data_dictionary.csv`.

---

## 6. Acceptance Criteria

1. Running `python scripts/generate_data.py` produces all 6 CSVs in `data/raw/` with ~8,000–10,000 employees and documented data-quality defects.
2. Running `python scripts/clean_data.py` outputs clean CSVs in `data/clean/` and `reports/data_quality_log.csv` with zero unresolved integrity violations.
3. Running `python scripts/analyze_data.py` produces `reports/kpis.json` and $\ge 6$ charts in `reports/charts/`.
4. `notebooks/Employee_Attrition_Analysis.ipynb` executes cleanly from start to finish via `nbconvert --execute`.
5. `app/streamlit_app.py` launches without errors, renders 4+ KPI cards, 4+ Plotly charts, interactive sidebar filters, data table, insights, and CSV download.
6. Oracle SQL scripts (`oracle_schema.sql`, `oracle_load.sql`, `oracle_queries.sql`, `oracle_views.sql`) are syntactically valid Oracle SQL covering all 12 required analytical queries.
7. All insights in `docs/insights.md` and `README.md` match actual computed outputs and explicitly note the synthetic nature of the dataset.
