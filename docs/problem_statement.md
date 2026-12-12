# Problem Statement, Objectives, Business Questions, and KPIs

## 1. Problem Statement

Multi-campus education institutions lose valuable faculty, administrative, technical, and student-support staff through resignations, contract endings, retirements, and terminations, which disrupts academic continuity and increases recruitment costs. Without a unified analytical pipeline, HR teams cannot identify which departments, job roles, or campuses experience the highest turnover, when in the employee lifecycle departures occur, or how workload, compensation, job satisfaction, promotion gaps, and manager effects relate to attrition. This project builds an end-to-end, reproducible HR analytics solution—spanning synthetic data engineering, data cleaning, Oracle SQL star-schema modeling, Python statistical analysis, and interactive BI dashboards—to transform raw HR records into actionable retention insights.

---

## 2. Measurable Project Objectives

1. **Data Engineering & Quality Assurance:** Design and generate a reproducible synthetic multi-campus HR dataset (~9,000 employee records across 2021–2025) with controlled data-quality anomalies, and build an automated Python cleaning pipeline that logs 100% of corrections and achieves zero referential-integrity or domain-rule violations in `data/clean/`.
2. **Relational & Dimensional Modeling:** Architect and implement an Oracle SQL star schema (`FACT_EMPLOYMENT`, `FACT_ENGAGEMENT`, `FACT_PERFORMANCE`, and 8 dimension tables) alongside 12+ analytical SQL queries and views that quantify attrition rates, tenure patterns, compa-ratio gaps, and manager-level turnover.
3. **KPI & Statistical Analysis:** Compute 10+ standardized HR KPIs using headcount-based denominators, generate at least 6 publication-ready visualizations in `reports/charts/`, and evaluate a baseline attrition-risk classification model with precision/recall metrics on synthetic data.
4. **Interactive Decision Support:** Deliver an interactive Streamlit dashboard (`app/streamlit_app.py`) and Power BI-ready data exports with DAX measures, enabling HR managers and academic administrators to filter turnover metrics by campus, department, job role, hire cohort, and manager.

---

## 3. Five Key Business Questions

1. **Trend & Voluntary Share:** What are the overall and voluntary attrition rates across the 2021–2025 period, and how has annual turnover evolved year over year?
2. **Organizational Hotspots:** Which academic or administrative departments, job roles, job levels, and campuses experience the highest attrition rates?
3. **Employee Lifecycle Timing:** At which tenure bands do employees leave most frequently, and what is the early (first-year) attrition rate across hire cohorts?
4. **Workplace & Compensation Drivers:** How strongly are overtime workload, low job satisfaction, below-band compensation (compa-ratio < 1.0), and promotion stagnation (3+ years since last promotion) associated with higher attrition?
5. **Regretted Loss & Leadership Impact:** What share of leavers are high performers (rating $\ge 4$, regretted attrition), and which managers' teams exhibit unusually high turnover compared to the institutional baseline?

---

## 4. Project Scope and Limitations

### Scope
- **Domain:** Fictional multi-campus education institution group comprising Engineering, Sciences, Management and Humanities, Administration, Admissions and Student Services, Finance and Accounts, IT Services, Human Resources, Library and Research Support, and Examination Cell across multiple campuses and regions.
- **Workforce:** Faculty, Administration, Technical, Student Support, and Research staff across Full-time, Part-time, and Contract employment types (2021–2025).
- **Deliverables:** Synthetic data generator, Python cleaning & KPI scripts, Oracle SQL schema/load/queries/views, Jupyter Notebook, Power BI exports & DAX measures, Streamlit dashboard, and full documentation.

### Limitations
- **Synthetic Data Only:** All records are artificially generated using a fixed random seed; findings reflect relationships encoded in the generator and must not be treated as empirical facts about any real institution.
- **No Causal Inference:** Observational associations (e.g., between overtime and attrition) do not prove causation.
- **Ethical Boundaries:** Protected attributes (`gender`, `date_of_birth`/age, `marital_status`) are included strictly for aggregate fairness monitoring and are never used for individual-level scoring or decision-making.
- **Local Execution Context:** Oracle SQL scripts target Oracle Database 19c+ syntax; if an Oracle instance is unavailable locally, SQL syntax is validated by review and an optional SQLite alternative is kept separate if needed.

---

## 5. Measurable Key Performance Indicators (KPIs)

| KPI Name | Formula | Numerator | Denominator | Time Period | Explanation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Overall Attrition Rate (%)** | $\frac{\text{Leavers}}{\text{Average Headcount}} \times 100$ | Total employees who exited (all termination types) during period | $\frac{\text{Opening Headcount} + \text{Closing Headcount}}{2}$ | Annual (2021–2025) or full window | Measures total workforce turnover relative to average active staffing. |
| **Voluntary Attrition Rate (%)** | $\frac{\text{Voluntary Leavers}}{\text{Average Headcount}} \times 100$ | Employees with `termination_type = 'Resignation'` in period | $\frac{\text{Opening Headcount} + \text{Closing Headcount}}{2}$ | Annual or full window | Isolates employee-initiated departures, which are most actionable for retention. |
| **Retention Rate (%)** | $100 - \text{Overall Attrition Rate}$ | N/A (complement of attrition rate) | Same average headcount as attrition rate | Annual or full window | Represents the percentage of the average workforce retained during the period. |
| **Early Attrition Rate (%)** | $\frac{\text{Leavers with Tenure} < 1 \text{ yr}}{\text{Hires in Same Cohort}} \times 100$ | Cohort hires whose `tenure_years < 1.0` at termination | Total employees hired in the same cohort year | By hire cohort (2021–2024; 2025 partial) | Tracks onboarding effectiveness and early role-fit failures. |
| **Average Tenure (Leavers vs. Stayers)** | $\frac{\sum \text{Tenure (Years)}}{N}$ | Sum of `tenure_years` for group (leavers at exit; stayers at reference date `2025-12-31`) | Count of employees in respective group | Cumulative as of `2025-12-31` | Compares how long leavers stay before exiting versus active stayers. |
| **Regretted Attrition (%)** | $\frac{\text{High-Performing Leavers}}{\text{Total Leavers}} \times 100$ | Leavers whose latest `performance_rating >= 4` | Total leavers with a performance review | Full window or annual | Quantifies the proportion of departures representing top talent loss. |
| **Average Job Satisfaction (Leavers vs. Stayers)** | $\frac{\sum \text{Job Satisfaction}}{N_{\text{surveyed}}}$ | Sum of latest `job_satisfaction` scores (1–4 scale, non-null) | Count of surveyed employees in group | Latest available survey per employee | Measures sentiment gap between departing and retained staff. |
| **Overtime Attrition Gap (pp)** | $\text{Rate}_{\text{OT}} - \text{Rate}_{\text{No-OT}}$ | Difference in group attrition rates | Group-specific average headcount / population | Full window or annual | Quantifies excess turnover (in percentage points) among overtime staff. |
| **Compa-Ratio** | $\frac{\text{Monthly Income}}{\text{Median Income}_{\text{Job Level}}}$ | Employee's `monthly_income` | Median `monthly_income` for the same `job_level` | Point-in-time / current salary | Indicates pay competitiveness; $< 1.0$ means paid below level median. |
| **Promotion Stagnation Rate (%)** | $\frac{\text{Active Staff with } \ge 3 \text{ yrs Since Promotion}}{\text{Active Headcount}} \times 100$ | Active employees with `years_since_last_promotion >= 3` | Total active headcount (`2025-12-31`) | Point-in-time (`2025-12-31`) | Identifies career-progression bottlenecks that elevate flight risk. |
