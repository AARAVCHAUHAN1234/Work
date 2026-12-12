# Public Dataset Research & Selection Rationale

Before designing the synthetic dataset for **Employee Attrition Analysis**, three publicly available HR analytics datasets were evaluated and verified against their primary sources.

---

## 1. Evaluated Public Datasets

| Attribute | Dataset 1 | Dataset 2 | Dataset 3 |
| :--- | :--- | :--- | :--- |
| **Dataset Name** | IBM HR Analytics Employee Attrition & Performance | Human Resources Data Set (`HRDataset_v14.csv`) | HR Analytics: Job Change of Data Scientists |
| **Source** | Kaggle (`pavansubhasht/ibm-hr-analytics-attrition-dataset`) | Kaggle (`rhuebner/human-resources-data-set`) by Dr. Rich Huebner & Dr. Carla Patalano | Kaggle (`arashnic/hr-analytics-job-change-of-data-scientists`) |
| **Direct Link** | https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset | https://www.kaggle.com/datasets/rhuebner/human-resources-data-set | https://www.kaggle.com/datasets/arashnic/hr-analytics-job-change-of-data-scientists |
| **License** | Open Database License (ODbL) | CC-BY-NC-ND 4.0 (Non-Commercial, No-Derivatives) | CC0: Public Domain |
| **Number of Records** | **1,470** rows (verified) | **311** rows (verified) | **19,158** training rows + **2,129** test rows (verified) |
| **Columns** | **35** columns (`Age`, `Attrition`, `Department`, `MonthlyIncome`, `JobSatisfaction`, `OverTime`, `YearsAtCompany`, etc.) | **36** columns (`EmpID`, `Salary`, `Position`, `Department`, `ManagerName`, `DateofHire`, `DateofTermination`, `TermReason`, `EngagementSurvey`, etc.) | **14** columns (`enrollee_id`, `city_development_index`, `experience`, `training_hours`, `target`, etc.) |
| **Is It Synthetic?** | **Yes** — fictional dataset created by IBM data scientists for educational/demo use. | **Yes** — synthetic case-study dataset created for HR analytics coursework. | **Not verified** (sourced from recruitment/training portal records; anonymized). |
| **Suitability for This Project** | **Partial / Insufficient:** Lacks hire/termination dates, multi-year longitudinal reviews/surveys, manager hierarchy IDs, exit interviews, and education-sector roles. | **Partial / Insufficient:** Contains dates, manager names, and termination reasons, but only 311 rows (too small for multi-campus cohort/SQL/BI analysis) and corporate rather than education roles. | **Low:** Models job-seeking candidates rather than internal employee attrition; lacks salary, tenure, manager, department, and exit data. |

---

## 2. Decision: Realistic Synthetic Dataset

None of the verified public datasets support all analytical requirements of this project:
1. **Multi-year longitudinal tracking (2021–2025)** with opening/closing headcount denominators and cohort survival.
2. **Education-sector organizational structure** (Academic colleges, school wing, administrative offices; Faculty, Research, Technical, Student Support, and Administration roles).
3. **Multi-table star-schema relationships** (`employees`, `departments`, `job_roles`, `performance_reviews`, `engagement_surveys`, `exit_interviews`) with valid manager hierarchies.
4. **Controlled data-quality anomalies** to demonstrate realistic ETL cleaning and auditing.

Therefore, a **deterministic synthetic dataset** (~9,000 employees, seed `42`) was engineered in `scripts/generate_data.py`, and its domain driver logic is documented in [data_generation_logic.md](file:///c:/Users/chauh/Desktop/project/HCL/Employee-Attrition-Analysis/docs/data_generation_logic.md).
