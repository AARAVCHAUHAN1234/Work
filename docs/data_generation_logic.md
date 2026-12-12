# Synthetic Data Generation & Driver Logic

## 1. Overview
`scripts/generate_data.py` generates six interconnected CSV files in `data/raw/` using fixed random seeds (`np.random.default_rng(42)` and `random.seed(42)`), ensuring 100% reproducibility. The dataset models a fictional multi-campus education institution group (**EduGroup**) over a 5-year window (**2021-01-01 to 2025-12-31**).

## 2. Organizational Structure
- **Campuses & Regions:**
  - `North Campus` (North), `Main University Campus` (Central), `South Engineering Campus` (South), `West School Wing` (West), `Central Admin Hub` (Central).
- **10 Departments (`departments.csv`):**
  - *Academic:* Engineering, Sciences, Management and Humanities
  - *Administrative:* Administration, Finance and Accounts, Human Resources, Examination Cell
  - *Support:* Admissions and Student Services, IT Services, Library and Research Support
- **12 Job Roles (`job_roles.csv`) across 5 Job Families & 5 Levels:**
  - *Faculty:* Professor (L5), Associate Professor (L4), Assistant Professor (L3), Teaching Assistant (L1)
  - *Research:* Research Associate (L2)
  - *Technical:* Lab Technician (L2), IT Support Engineer (L2)
  - *Student Support:* Student Counsellor (L2), Librarian (L3)
  - *Administration:* Administrative Officer (L3), HR Executive (L2), Accounts Executive (L2)

## 3. Attrition Driver Logic
To ensure realistic, non-trivial patterns without making every employee a leaver:
- **Target Annual Attrition:** ~10–18% per year, predominantly voluntary (`Resignation` ~70% of leavers, `Contract End` ~15%, `Termination` ~8%, `Retirement` ~7%).
- **Multi-Factor Propensity Score:** Each employee's exit probability is computed via a logistic function combining:
  - **Overtime (`overtime_flag = 1`):** Increases attrition log-odds by `+0.85`.
  - **Low Job Satisfaction (`job_satisfaction <= 2`):** Increases log-odds by `+0.95`.
  - **Below-Band Pay (`compa_ratio < 0.90`):** Increases log-odds by `+0.70`.
  - **Promotion Stagnation (`years_since_last_promotion >= 3`):** Increases log-odds by `+0.60`.
  - **Short Tenure (`tenure < 1.5 years`):** Increases log-odds by `+0.55`.
  - **Long Commute (`distance_from_home_km > 25`):** Increases log-odds by `+0.35`.
  - **Contract Employment (`Contract` / `Part-time`):** Increases log-odds by `+0.65`.
  - **Manager Effect:** ~8% of managers are designated as high-turnover managers (`+0.80` log-odds for their direct reports).
  - **Stochastic Noise:** Gaussian noise (`sigma = 0.35`) ensures realistic variance.
- **Education-Specific Seasonality & Exit Reasons:**
  - Voluntary and contract exits peak around academic-year boundaries (**June–August** and **December–January**).
  - Faculty leavers have elevated probability of citing `Academic Workload`.
  - Part-time and contract staff have elevated `Contract End` exits.
  - Older leavers (age >= 60) are routed to `Retirement`.

## 4. Controlled Data-Quality Anomalies Injected
To test and demonstrate the cleaning pipeline (`scripts/clean_data.py`), the following anomalies are deliberately injected into `data/raw/employees.csv` and `data/raw/engagement_surveys.csv`:
1. **Duplicate records:** 45 exact/near-duplicate employee rows appended.
2. **Missing manager IDs:** ~180 employees set to blank/NaN `manager_id`.
3. **Missing survey scores:** ~300 engagement survey rows with NaN in `job_satisfaction` or `work_life_balance`.
4. **Inconsistent `attrition_flag`:** Mixed encodings (`Y`, `N`, `Yes`, `No`, `1`, `0`).
5. **Inconsistent categorical labels:** Mixed casing/abbreviations in `gender` (`M`, `male`, `F`, `female`) and whitespace in `campus`/`employment_status`.
6. **Non-standard date formats:** ~120 `hire_date` or `termination_date` values formatted as `DD/MM/YYYY` or `MM-DD-YYYY`.
7. **Negative tenure:** ~25 leavers with `termination_date` earlier than `hire_date`.
8. **Flag/date mismatches:** ~30 leavers missing `termination_date`, and ~20 active employees erroneously assigned a `termination_date`.
9. **Invalid numeric values:** ~25 rows with `monthly_income <= 0`, and ~20 rows with `date_of_birth` yielding age `< 18` or `> 70`.
10. **Invalid status/termination types:** ~25 rows with typos like `Actve`, `Resigned_Old`, or `Unknown_Term`.
11. **Orphan foreign keys:** ~20 rows assigned non-existent `department_id` (`DEPT_999`).
