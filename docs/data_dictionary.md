# Data Dictionary — Employee Attrition Analysis

All datasets model a fictional multi-campus education institution group (2021–2025). Cleaned tables in `data/clean/` enforce strict primary keys (PK), foreign keys (FK), standardized categories, and business rules.

---

## Business Rules
1. `attrition_flag = 1` requires a non-null `termination_date` (`>= hire_date`), a valid `termination_type` (`Resignation`, `Termination`, `Retirement`, `Contract End`), and `employment_status` in `{'Resigned', 'Terminated', 'Retired'}`.
2. `attrition_flag = 0` (Active, On Leave, Notice Period) requires `termination_date` and `termination_type` to be `NULL` / empty.
3. `hire_date <= termination_date <= 2025-12-31`.
4. `monthly_income > 0` and employee age at reference date (`2025-12-31`) must be between `18` and `70`.
5. Missing `manager_id` values are retained and flagged (`manager_unknown_flag = 1`, `manager_id = 'UNKNOWN'`).
6. Missing survey scores remain `NULL` (never coerced to `1`) and are excluded from mean satisfaction denominators.

---

## 1. `employees.csv` (PK: `employee_id`)

| Table Name | Column Name | Data Type | Description | Example Value | Validation Rule |
| :--- | :--- | :--- | :--- | :--- | :--- |
| employees | employee_id | VARCHAR(20) | Unique employee identifier (PK) | `EMP_00001` | NOT NULL, UNIQUE, pattern `EMP_XXXXX` |
| employees | employee_name | VARCHAR(100) | Synthetic full name of employee | `Aarav Sharma` | NOT NULL |
| employees | gender | VARCHAR(20) | Gender identity (fairness monitoring only) | `Female` | IN (`Male`, `Female`, `Non-Binary`) |
| employees | date_of_birth | DATE | Synthetic birth date | `1988-04-12` | NOT NULL, `YYYY-MM-DD`, age 18–70 as of `2025-12-31` |
| employees | marital_status | VARCHAR(20) | Marital status (fairness monitoring only) | `Married` | IN (`Married`, `Single`, `Divorced`) |
| employees | education_level | VARCHAR(30) | Highest academic qualification | `PhD` | IN (`Bachelor's`, `Master's`, `PhD`, `Diploma`) |
| employees | department_id | VARCHAR(20) | Department identifier (FK -> `departments`) | `DEPT_01` | NOT NULL, must exist in `departments.department_id` |
| employees | job_role_id | VARCHAR(20) | Job role identifier (FK -> `job_roles`) | `ROLE_03` | NOT NULL, must exist in `job_roles.job_role_id` |
| employees | manager_id | VARCHAR(20) | Direct manager's `employee_id` (FK -> `employees` or `UNKNOWN`) | `EMP_00142` | Nullable/UNKNOWN; flagged via `manager_unknown_flag` |
| employees | campus | VARCHAR(50) | Campus name | `North Campus` | NOT NULL, standardized title case |
| employees | region | VARCHAR(30) | Geographic region of campus | `North` | IN (`North`, `South`, `Central`, `West`) |
| employees | employment_type | VARCHAR(20) | Contract classification | `Full-time` | IN (`Full-time`, `Part-time`, `Contract`) |
| employees | hire_date | DATE | Date employee joined institution | `2021-07-01` | NOT NULL, `YYYY-MM-DD`, `<= 2025-12-31` |
| employees | termination_date | DATE | Date employee exited (NULL if active) | `2024-06-30` | NULL if `attrition_flag = 0`; `>= hire_date` if `attrition_flag = 1` |
| employees | termination_type | VARCHAR(30) | Exit category | `Resignation` | IN (`Resignation`, `Termination`, `Retirement`, `Contract End`) or NULL |
| employees | employment_status | VARCHAR(30) | Current employment status | `Active` | IN (`Active`, `On Leave`, `Notice Period`, `Resigned`, `Terminated`, `Retired`) |
| employees | monthly_income | DECIMAL(12,2) | Gross monthly salary (INR) | `84500.00` | NOT NULL, `> 0` |
| employees | distance_from_home_km | DECIMAL(5,1) | One-way commute distance in km | `14.2` | `>= 0` |
| employees | overtime_flag | INTEGER | Regular overtime indicator | `1` | IN (`0`, `1`) |
| employees | num_prior_employers | INTEGER | Count of prior employers | `2` | `>= 0` |
| employees | total_working_years | INTEGER | Total career experience (years) | `9` | `>= 0` |
| employees | years_since_last_promotion | INTEGER | Years elapsed since last promotion | `3` | `>= 0` |
| employees | last_salary_hike_percent | DECIMAL(5,1) | Most recent annual salary increment (%) | `8.5` | `> 0` |
| employees | attrition_flag | INTEGER | Target indicator: 1 = leaver, 0 = stayer | `1` | IN (`0`, `1`) |
| employees | manager_unknown_flag | INTEGER | Derived: 1 if `manager_id` was missing | `0` | IN (`0`, `1`) |
| employees | age | DECIMAL(5,1) | Derived: age at `2025-12-31` (or exit) | `37.7` | BETWEEN `18` AND `70` |
| employees | tenure_years | DECIMAL(6,2) | Derived: tenure at exit (leavers) or `2025-12-31` (stayers) | `3.00` | `>= 0` |
| employees | compa_ratio | DECIMAL(6,3) | Derived: `monthly_income / median(job_level)` | `0.965` | `> 0` |

---

## 2. `departments.csv` (PK: `department_id`)

| Table Name | Column Name | Data Type | Description | Example Value | Validation Rule |
| :--- | :--- | :--- | :--- | :--- | :--- |
| departments | department_id | VARCHAR(20) | Unique department ID (PK) | `DEPT_01` | NOT NULL, UNIQUE |
| departments | department_name | VARCHAR(100) | Official department name | `Engineering` | NOT NULL, UNIQUE |
| departments | department_type | VARCHAR(30) | Functional category | `Academic` | IN (`Academic`, `Administrative`, `Support`) |

---

## 3. `job_roles.csv` (PK: `job_role_id`)

| Table Name | Column Name | Data Type | Description | Example Value | Validation Rule |
| :--- | :--- | :--- | :--- | :--- | :--- |
| job_roles | job_role_id | VARCHAR(20) | Unique job role ID (PK) | `ROLE_03` | NOT NULL, UNIQUE |
| job_roles | job_role_title | VARCHAR(100) | Role title | `Assistant Professor` | NOT NULL, UNIQUE |
| job_roles | job_family | VARCHAR(50) | Workforce family | `Faculty` | IN (`Faculty`, `Administration`, `Technical`, `Student Support`, `Research`) |
| job_roles | job_level | INTEGER | Seniority grade (1 = entry, 5 = senior) | `3` | BETWEEN `1` AND `5` |
| job_roles | salary_band_min | DECIMAL(12,2) | Minimum monthly salary for role | `62000.00` | `> 0` |
| job_roles | salary_band_max | DECIMAL(12,2) | Maximum monthly salary for role | `100000.00` | `>= salary_band_min` |

---

## 4. `performance_reviews.csv` (PK: `review_id`, FK: `employee_id`)

| Table Name | Column Name | Data Type | Description | Example Value | Validation Rule |
| :--- | :--- | :--- | :--- | :--- | :--- |
| performance_reviews | review_id | VARCHAR(20) | Unique review record ID (PK) | `REV_000001` | NOT NULL, UNIQUE |
| performance_reviews | employee_id | VARCHAR(20) | Employee ID (FK -> `employees`) | `EMP_00001` | NOT NULL, must exist in `employees` |
| performance_reviews | review_year | INTEGER | Calendar year of review | `2024` | BETWEEN `2021` AND `2025` |
| performance_reviews | performance_rating | INTEGER | Annual appraisal score | `4` | BETWEEN `1` AND `5` |
| performance_reviews | goals_achieved_pct | DECIMAL(5,1) | Percentage of annual goals met | `88.5` | BETWEEN `0` AND `100` |
| performance_reviews | training_hours | INTEGER | Completed training/PD hours | `24` | `>= 0` |
| performance_reviews | promoted_flag | INTEGER | Promoted in review year (1/0) | `0` | IN (`0`, `1`) |

---

## 5. `engagement_surveys.csv` (PK: `survey_id`, FK: `employee_id`)

| Table Name | Column Name | Data Type | Description | Example Value | Validation Rule |
| :--- | :--- | :--- | :--- | :--- | :--- |
| engagement_surveys | survey_id | VARCHAR(20) | Unique survey response ID (PK) | `SURV_000001` | NOT NULL, UNIQUE |
| engagement_surveys | employee_id | VARCHAR(20) | Employee ID (FK -> `employees`) | `EMP_00001` | NOT NULL, must exist in `employees` |
| engagement_surveys | survey_year | INTEGER | Calendar year of survey | `2024` | BETWEEN `2021` AND `2025` |
| engagement_surveys | job_satisfaction | INTEGER | Job satisfaction (1–4, nullable) | `3` | NULL or BETWEEN `1` AND `4` |
| engagement_surveys | work_life_balance | INTEGER | Work-life balance (1–4, nullable) | `2` | NULL or BETWEEN `1` AND `4` |
| engagement_surveys | environment_satisfaction | INTEGER | Work environment (1–4, nullable) | `3` | NULL or BETWEEN `1` AND `4` |
| engagement_surveys | manager_relationship | INTEGER | Relationship with manager (1–4, nullable) | `4` | NULL or BETWEEN `1` AND `4` |
| engagement_surveys | engagement_score | DECIMAL(5,1) | Composite engagement index (0–100) | `72.5` | BETWEEN `0` AND `100` |

---

## 6. `exit_interviews.csv` (PK: `exit_id`, FK: `employee_id`)

| Table Name | Column Name | Data Type | Description | Example Value | Validation Rule |
| :--- | :--- | :--- | :--- | :--- | :--- |
| exit_interviews | exit_id | VARCHAR(20) | Unique exit interview ID (PK) | `EXIT_00001` | NOT NULL, UNIQUE |
| exit_interviews | employee_id | VARCHAR(20) | Leaver's employee ID (FK -> `employees`) | `EMP_00014` | NOT NULL, must exist in `employees` with `attrition_flag = 1` |
| exit_interviews | exit_date | DATE | Date of exit interview / departure | `2024-06-30` | NOT NULL, `YYYY-MM-DD` |
| exit_interviews | primary_reason | VARCHAR(50) | Main reason for leaving | `Academic Workload` | NOT NULL, controlled vocabulary |
| exit_interviews | secondary_reason | VARCHAR(50) | Secondary reason (nullable) | `Work-Life Balance` | NULL or controlled vocabulary |
| exit_interviews | would_recommend_employer | VARCHAR(5) | Employer recommendation | `No` | IN (`Yes`, `No`) |
| exit_interviews | notice_period_days | INTEGER | Notice period served (days) | `30` | `>= 0` |
