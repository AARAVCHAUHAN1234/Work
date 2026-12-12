# Power BI Dashboard Setup & Design Guide

> **Note:** Power BI Desktop is not installed in this headless build environment, so a compiled `.pbix` file is not included. All Power BI-ready cleaned CSVs (`data/clean/*.csv`) and the complete DAX measure library (`powerbi/measures.dax`) are provided to build the `.pbix` in under 15 minutes.

---

## 1. Data Model & Relationships
1. Open **Power BI Desktop** → **Get Data → Text/CSV** and load all 6 files from `data/clean/`:
   - `employees.csv` (Fact / Core)
   - `departments.csv` (Dimension)
   - `job_roles.csv` (Dimension)
   - `performance_reviews.csv` (Fact)
   - `engagement_surveys.csv` (Fact)
   - `exit_interviews.csv` (Dimension / Fact)
2. Create a calculated Calendar table (`DimDate = CALENDAR(DATE(2015,1,1), DATE(2025,12,31))`) with `Year`, `Quarter`, and `Month` columns.
3. Configure **1:Many (Single-direction)** relationships in **Model View**:
   - `departments[department_id]` → `employees[department_id]`
   - `job_roles[job_role_id]` → `employees[job_role_id]`
   - `employees[employee_id]` → `performance_reviews[employee_id]`
   - `employees[employee_id]` → `engagement_surveys[employee_id]`
   - `employees[employee_id]` → `exit_interviews[employee_id]`
   - `DimDate[Date]` → `employees[hire_date]` (Active)
   - `DimDate[Date]` → `employees[termination_date]` (Inactive — activate via `USERELATIONSHIP` for exit-date visuals)

---

## 2. Three-Page Dashboard Layout

### Page 1: Executive Overview
- **KPI Cards:** `Current Headcount`, `Total Leavers`, `Attrition Rate %`, `Voluntary Attrition %`
- **Visuals:**
  - Line Chart: Yearly Attrition Trend (2021–2025) with drill-down `Year → Quarter`
  - Horizontal Bar Chart: Attrition Rate % by Department (drill-down `Department → Job Role`)
  - Clustered Bar Chart: Attrition Rate % by Job Family
  - Donut Chart: Workforce Distribution by `employment_status`

### Page 2: Attrition Drivers
- **Visuals:**
  - Column Chart: Leaver Share % by Tenure Band (`<1 yr`, `1–2 yrs`, `2–5 yrs`, `5+ yrs`)
  - Clustered Column Chart: Attrition by `overtime_flag` × Job Satisfaction Band
  - Column Chart: Attrition by Compa-Ratio Band (`<0.90`, `0.90–1.05`, `>1.05`)
  - Bar Chart: Attrition by `years_since_last_promotion`
  - Horizontal Bar Chart: Primary Exit Reasons (`exit_interviews[primary_reason]`)

### Page 3: Workforce, Performance & Engagement
- **Visuals:**
  - Stacked Bar / Map: Headcount by `campus` and `region`
  - Column Chart: Performance Rating Distribution (1–5) & `Regretted Attrition %` Card
  - Matrix / Heatmap: Average Engagement Score & Job Satisfaction by Department
  - Table: Manager-Level Attrition (`manager_id`, Team Size, Leavers, Attrition Rate %) filtered to Team Size >= 15

---

## 3. Global Slicers & Theme
- **Slicers (Synced across all 3 pages):** Hire Date Range, Department, Job Role, Campus, Region, Employment Type, Manager ID.
- **Theme:** Slate Navy (`#1E293B`), Institutional Blue (`#2563EB`), Alert Coral (`#EF4444`), and Mint (`#10B981`).
- Save final workbook as `powerbi/Employee_Attrition_Analysis.pbix`.
