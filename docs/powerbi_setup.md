# Power BI Dashboard Setup & Design Guide

> **Note:** Power BI Desktop is not installed in the automated build environment; therefore, no `.pbix` binary file has been generated. Instead, this repository provides **Power BI-ready CSV exports** (`powerbi/exports/`), complete **DAX measures** (`powerbi/measures.dax`), and step-by-step instructions to build and save `Employee_Attrition_Analysis.pbix`.

---

## 1. Ready-to-Import Data Exports (`powerbi/exports/`)

1. `fact_employment.csv` (one row per employee, enriched with `latest_performance_rating`, `tenure_band`, `compa_band`, `promotion_gap_band`)
2. `fact_engagement.csv` (annual engagement survey records)
3. `fact_performance.csv` (annual performance review records)
4. `dim_department.csv`
5. `dim_job_role.csv`
6. `dim_exit_reason.csv`
7. `dim_date.csv` (calendar table `2016-01-01` to `2025-12-31` with `Year`, `Quarter`, `Month`, `Academic Term`)

---

## 2. Data Model & Relationships

1. Open **Power BI Desktop** -> **Get Data** -> **Text/CSV** and import all 7 CSVs from `powerbi/exports/`.
2. Mark `dim_date` as a **Date Table** (`Table tools -> Mark as date table -> date`).
3. Create the following **1-to-Many (`1:*`) single-direction** relationships:
   - `dim_department[department_id]` -> `fact_employment[department_id]`
   - `dim_job_role[job_role_id]` -> `fact_employment[job_role_id]`
   - `fact_employment[employee_id]` -> `fact_engagement[employee_id]`
   - `fact_employment[employee_id]` -> `fact_performance[employee_id]`
   - `fact_employment[employee_id]` -> `dim_exit_reason[employee_id]` *(1:1 / 1:0..1)*
   - `dim_date[date]` -> `fact_employment[hire_date]` (**Active** relationship)
   - `dim_date[date]` -> `fact_employment[termination_date]` (**Inactive** relationship — activated by `USERELATIONSHIP` in `[Total Leavers]`)
4. Create a `_Measures` table (`Enter Data -> _Measures`) and paste the formulas from [measures.dax](file:///c:/Users/chauh/Desktop/project/HCL/Employee-Attrition-Analysis/powerbi/measures.dax).

---

## 3. Three-Page Dashboard Layout & Theme

**Theme:** HR Analytics Navy & Teal (`#1F4E79` primary, `#2E75B6` accent, `#D96B43` alert/leaver highlight, `#F8FAFC` canvas background).

### Page 1: Executive Overview
- **KPI Cards (Top Row):** `Current Headcount`, `Total Leavers`, `Attrition Rate %`, `Voluntary Attrition %`
- **Visuals:**
  1. Line & Clustered Column Chart: Yearly Attrition Trend (`dim_date[Year]` with drill-down to `Quarter` vs. `Attrition Rate %` & `Voluntary Attrition %`).
  2. Horizontal Bar Chart: `Attrition Rate %` by `dim_department[department_name]` (drill-down to `dim_job_role[job_role_title]`).
  3. Bar Chart: `Attrition Rate %` by `dim_job_role[job_family]`.
  4. Donut Chart: `employment_status` distribution.

### Page 2: Attrition Drivers
- **Visuals:**
  1. Column Chart: Leaver share / `Attrition Rate %` by `tenure_band` (`<1 yr`, `1-2 yrs`, `3-5 yrs`, `5+ yrs`).
  2. Clustered Bar Chart: Attrition by `overtime_flag` (`Overtime` vs. `No Overtime`).
  3. Column Chart: Attrition by `job_satisfaction` band (`Low 1-2`, `Medium 3`, `High 4`).
  4. Column Chart: Attrition by `compa_band` (`<0.90`, `0.90-1.05`, `>1.05`).
  5. Column Chart: Attrition by `promotion_gap_band` (`0 yrs`, `1-2 yrs`, `3-4 yrs`, `5+ yrs`).
  6. Ranked Bar Chart: Top `primary_reason` from `dim_exit_reason`.

### Page 3: Workforce, Performance & Engagement
- **Visuals:**
  1. Stacked Bar / Map: `Current Headcount` by `campus` and `region`.
  2. Column Chart: `performance_rating` distribution (1–5) split by Leavers vs. Stayers.
  3. KPI / Gauge: `Regretted Attrition %`.
  4. Matrix / Clustered Bar: `Average Job Satisfaction` and `engagement_score` by `department_name`.
  5. Table: Manager-level attrition (`manager_id`, Team Size, Leavers, Attrition %, filtered to Team Size >= 15).

### Interactive Slicers (Synced Across All Pages)
- Hire Date Range (`dim_date[date]`)
- Department (`dim_department[department_name]`)
- Job Role (`dim_job_role[job_role_title]`)
- Campus & Region (`campus`, `region`)
- Employment Type (`employment_type`)
- Manager (`manager_id`)

---

## 4. Saving the `.pbix` File
Once visuals and slicers are arranged, select **File -> Save As** -> `Employee-Attrition-Analysis/powerbi/Employee_Attrition_Analysis.pbix`.
