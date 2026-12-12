# Star Schema & ER Architecture — Employee Attrition Analysis

## 1. Star Schema Overview

The analytical warehouse uses a **multi-fact galaxy/star schema** implemented in Oracle SQL (`sql/oracle_schema.sql`), centered around three fact tables at distinct grains and eight conformed dimension tables.

### Fact Tables
1. **`FACT_EMPLOYMENT` (Grain: 1 row per employee)**
   - **Measures:** `tenure_years`, `monthly_income`, `compa_ratio`, `last_salary_hike_percent`, `years_since_last_promotion`, `attrition_flag`, `overtime_flag`, `unknown_manager_flag`.
   - **Foreign Keys:** `employee_id`, `department_id`, `job_role_id`, `manager_id`, `campus_id`, `hire_date_key`, `termination_date_key`, `status_id`, `exit_reason_id`.
2. **`FACT_ENGAGEMENT` (Grain: 1 row per employee per survey year)**
   - **Measures:** `job_satisfaction`, `work_life_balance`, `environment_satisfaction`, `manager_relationship`, `engagement_score`, `has_missing_scores`.
3. **`FACT_PERFORMANCE` (Grain: 1 row per employee per review year)**
   - **Measures:** `performance_rating`, `goals_achieved_pct`, `training_hours`, `promoted_flag`.

### Dimension Tables
- **`DIM_EMPLOYEE`:** Demographics (`gender`, `date_of_birth`, `age_years`, `marital_status`), education, commute distance, prior employers.
- **`DIM_DEPARTMENT`:** Institutional departments (`Academic`, `Administrative`, `Support`).
- **`DIM_JOB_ROLE`:** Roles, job families (`Faculty`, `Administration`, `Technical`, `Student Support`, `Research`), job levels (1–5), and salary bands.
- **`DIM_MANAGER`:** Conformed manager hierarchy with `unknown_flag` for unassigned managers.
- **`DIM_CAMPUS`:** Multi-campus locations and geographic regions.
- **`DIM_DATE`:** Role-playing calendar dimension joined twice to `FACT_EMPLOYMENT` (`hire_date_key` and `termination_date_key`).
- **`DIM_EMPLOYMENT_STATUS`:** Workforce status (`Active`, `On Leave`, `Notice Period`, `Resigned`, `Terminated`, `Retired`) and `employment_type`.
- **`DIM_EXIT_REASON`:** `termination_type`, `primary_reason`, `secondary_reason`, and `would_recommend_employer`.

---

## 2. Mermaid ER / Star Schema Diagram

See [er_diagram.mmd](file:///c:/Users/chauh/Desktop/project/HCL/Employee-Attrition-Analysis/docs/er_diagram.mmd) for the full Mermaid source.

```mermaid
flowchart LR
    DE[DIM_EMPLOYEE] --> FE[FACT_EMPLOYMENT]
    DD[DIM_DEPARTMENT] --> FE
    DJ[DIM_JOB_ROLE] --> FE
    DM[DIM_MANAGER] --> FE
    DC[DIM_CAMPUS] --> FE
    DDT["DIM_DATE (Hire & Termination)"] --> FE
    DS[DIM_EMPLOYMENT_STATUS] --> FE
    DX[DIM_EXIT_REASON] --> FE
    DE --> FENG[FACT_ENGAGEMENT]
    DD --> FENG
    DE --> FPERF[FACT_PERFORMANCE]
    DD --> FPERF
```

---

## 3. Fact-to-Dimension Relationships
- **1:1 (`DIM_EMPLOYEE` ↔ `FACT_EMPLOYMENT`):** Isolates descriptive/protected employee attributes from numerical employment measures.
- **1:N (`DIM_DEPARTMENT`, `DIM_JOB_ROLE`, `DIM_CAMPUS`, `DIM_EMPLOYMENT_STATUS`, `DIM_MANAGER` → `FACT_EMPLOYMENT`):** Enables slice-and-dice aggregation across organizational units.
- **Role-Playing (`DIM_DATE` → `FACT_EMPLOYMENT`):** Joined via `hire_date_key` for cohort hiring analysis and via `termination_date_key` for monthly/yearly exit trends.
- **0..1 / Optional (`DIM_EXIT_REASON` → `FACT_EMPLOYMENT`):** Populated only for leavers (`attrition_flag = 1`); `NULL` for active employees.

---

## 4. Instructions to Recreate the Diagram in draw.io (diagrams.net)
1. Open [app.diagrams.net](https://app.diagrams.net/) and create a new blank diagram.
2. Click **Arrange → Insert → Advanced → Mermaid...**.
3. Paste the contents of `docs/er_diagram.mmd` and click **Insert**.
4. Alternatively, enable the **Entity Relationship** shape library (`+ More Shapes → Software → Entity Relationship`), place `FACT_EMPLOYMENT`, `FACT_ENGAGEMENT`, and `FACT_PERFORMANCE` in the center using a blue header, surround them with the 8 `DIM_*` tables in teal/green, and connect them using `1:N` / `0..1` crow's-foot connectors.
5. Export as `docs/star_schema_drawio.png` or `.drawio` for academic submission.
