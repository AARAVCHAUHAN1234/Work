# Public Dataset Evaluation & Synthetic Data Design

## 1. Evaluation of Publicly Available HR & Attrition Datasets

Before designing our synthetic dataset, three publicly available HR analytics datasets were evaluated against the project's requirements (multi-year dates 2021–2025, education-sector roles, manager hierarchy, performance reviews, engagement surveys, and exit interviews).

| Dataset Name | Source & Direct Link | License | Record Count | Available Columns (Summary) | Suitability for This Project |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **IBM HR Analytics Employee Attrition & Performance** | Kaggle (`pavansubhasht/ibm-hr-analytics-attrition-dataset`)<br>https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset | Open Database License (ODbL) / Database Contents License (DbCL) | **1,470 rows**, 35 columns *(verified)* | `Age`, `Attrition`, `Department`, `JobRole`, `MonthlyIncome`, `JobSatisfaction`, `OverTime`, `YearsAtCompany`, `YearsSinceLastPromotion`, etc. *(Synthetic dataset created by IBM data scientists)* | **Insufficient.** Single-snapshot cross-sectional data with no hire/termination dates, no multi-year trend, no manager hierarchy, no exit interviews, and corporate (Sales/R&D) rather than education-sector roles. |
| **Human Resources Data Set (v14)** | Kaggle (`rhuebner/human-resources-data-set`, Dr. Rich Huebner & Dr. Carla Patalano)<br>https://www.kaggle.com/datasets/rhuebner/human-resources-data-set | CC-BY-NC-ND 4.0 (Learning & Teaching) | **~311 rows** (v14), 36 columns *(verified)* | `EmpID`, `Employee_Name`, `Salary`, `Termd`, `Position`, `DOB`, `DateofHire`, `DateofTermination`, `TermReason`, `Department`, `ManagerID`, `PerformanceScore`, `EngagementSurvey`, `EmpSatisfaction`, `Absences` | **Insufficient.** Very small sample size (~311 employees) from a single U.S. SMB; lacks multi-campus structure, education-sector roles, and multi-year longitudinal review/survey tables. |
| **HR Analytics: Job Change of Data Scientists** | Kaggle (`arashnic/hr-analytics-job-change-of-data-scientists`)<br>https://www.kaggle.com/datasets/arashnic/hr-analytics-job-change-of-data-scientists | CC0: Public Domain | **19,158 train + 2,129 test rows**, 14 columns *(verified)* | `enrollee_id`, `city`, `gender`, `relevent_experience`, `enrolled_university`, `education_level`, `major_discipline`, `experience`, `company_size`, `training_hours`, `target` | **Unsuitable.** Models job-change intent of data science training enrollees rather than internal employee attrition; lacks hire/exit dates, departments, compensation, and manager hierarchy. |

### Decision
Because no verified public dataset combines **multi-year employment history (2021–2025)**, **education-sector roles**, **manager hierarchies**, **annual performance/engagement panels**, and **exit interviews** at an 8,000–10,000 employee scale, we generate a **reproducible synthetic dataset** (`SEED = 42`) tailored to a multi-campus education institution group.

---

## 2. Synthetic Data Generator Driver Logic (`scripts/generate_data.py`)

The generator models **9,000 unique base employees** across **10 departments**, **12 job roles**, and **5 campuses** over **2021–2025** (with prior-service hires dating back to 2016 so 2021 has a realistic opening headcount).

### 2.1 Attrition Probability Model
Each employee's exit propensity is governed by a logistic-style risk score combining:
- **Overtime Workload:** Employees with `overtime_flag = 1` have substantially higher resignation odds, especially among Faculty roles.
- **Job Satisfaction:** Lower average `job_satisfaction` (1–2) increases attrition probability.
- **Compensation Competitiveness (Compa-Ratio):** Employees paid below their job level's median (`compa_ratio < 0.92`) face higher exit risk.
- **Promotion Stagnation:** `years_since_last_promotion >= 3` elevates turnover propensity.
- **Employment Type:** `Contract` and `Part-time` staff have higher turnover, including `Contract End` exits.
- **Commute Distance:** Longer commutes (`> 25 km`) add moderate friction.
- **Manager Effect:** A subset of managers (~8% of managers) are assigned a "high-turnover team" effect to simulate leadership-driven attrition hotspots for SQL `HAVING` analysis.
- **Random Noise:** Stochastic variation ensures realistic overlap between leavers and stayers.

### 2.2 Education-Sector Seasonality & Exit Reasons
- **Academic-Year Seasonality:** Voluntary resignations and contract endings peak during **June–August** (post-spring/pre-fall academic transition) and **December–January** (semester break).
- **Exit Reasons:** Weighted by role and driver—`Academic Workload` is elevated for Faculty, `Contract End` for Contract/Part-time staff, `Retirement` for older employees (`age >= 60`), `Better Compensation` for low compa-ratio staff, and `Manager Issues` for high-turnover manager teams.

### 2.3 Controlled Data-Quality Defects Injected
To demonstrate realistic data-engineering and cleaning workflows in `scripts/clean_data.py`, `generate_data.py` injects documented defects into `data/raw/`:
1. **Duplicate employee records** (~120 rows).
2. **Missing `manager_id`** (~180 rows) and **missing survey scores** (~5% of survey cells).
3. **Inconsistent `attrition_flag` encodings** (`Y`, `N`, `Yes`, `No`, `1`, `0`).
4. **Inconsistent categorical labels** (`gender`, `employment_status`, `termination_type`, `campus` casing/typos/whitespace).
5. **Mixed date formats** (`YYYY-MM-DD`, `DD/MM/YYYY`, `MM-DD-YYYY`, `DD-Mon-YYYY`).
6. **Negative tenure** (`termination_date < hire_date`, ~35 rows).
7. **Status-date mismatches:** Leavers missing `termination_date` (~30 rows) and Active employees with a non-null `termination_date` (~25 rows).
8. **Out-of-range numeric values:** Zero/negative `monthly_income` (~30 rows) and unrealistic ages (`< 18` or `> 70`, ~25 rows).
9. **Invalid `employment_status` / `termination_type` labels** (~25 rows).
10. **Orphan foreign keys** (~20 employee rows with non-existent `department_id`/`job_role_id`, plus ~15 orphan review/survey rows).
