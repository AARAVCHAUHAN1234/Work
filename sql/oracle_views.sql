-- =============================================================================
-- Oracle SQL Analytical Views: Employee Attrition Analysis
-- Target: Oracle Database 19c+
-- =============================================================================

-- 1. Employee 360 View (joins latest performance rating and latest survey)
CREATE OR REPLACE VIEW VW_EMPLOYEE_360 AS
WITH latest_perf AS (
    SELECT employee_id, performance_rating, goals_achieved_pct,
           ROW_NUMBER() OVER (PARTITION BY employee_id ORDER BY review_year DESC) AS rn
    FROM FACT_PERFORMANCE
),
latest_eng AS (
    SELECT employee_id, job_satisfaction, work_life_balance, engagement_score,
           ROW_NUMBER() OVER (PARTITION BY employee_id ORDER BY survey_year DESC) AS rn
    FROM FACT_ENGAGEMENT
)
SELECT
    fe.employee_id,
    de.employee_name,
    de.gender,
    de.age,
    de.employment_type,
    dd.department_name,
    dd.department_type,
    dr.job_role_title,
    dr.job_family,
    dr.job_level,
    dc.campus_name,
    dc.region,
    dm.manager_id,
    dm.manager_name,
    dh.full_date AS hire_date,
    dh.year_num  AS hire_year,
    dt.full_date AS termination_date,
    dt.year_num  AS termination_year,
    ds.employment_status,
    ds.termination_type,
    er.primary_reason AS exit_primary_reason,
    fe.tenure_years,
    fe.monthly_income,
    fe.compa_ratio,
    fe.years_since_last_promotion,
    fe.overtime_flag,
    fe.attrition_flag,
    lp.performance_rating AS latest_performance_rating,
    le.job_satisfaction   AS latest_job_satisfaction,
    le.engagement_score   AS latest_engagement_score
FROM FACT_EMPLOYMENT fe
JOIN DIM_EMPLOYEE de          ON fe.employee_id = de.employee_id
JOIN DIM_DEPARTMENT dd        ON fe.department_id = dd.department_id
JOIN DIM_JOB_ROLE dr          ON fe.job_role_id = dr.job_role_id
JOIN DIM_CAMPUS dc            ON fe.campus_key = dc.campus_key
JOIN DIM_MANAGER dm           ON fe.manager_id = dm.manager_id
JOIN DIM_DATE dh              ON fe.hire_date_key = dh.date_key
LEFT JOIN DIM_DATE dt         ON fe.termination_date_key = dt.date_key
JOIN DIM_EMPLOYMENT_STATUS ds ON fe.status_key = ds.status_key
LEFT JOIN DIM_EXIT_REASON er  ON fe.exit_reason_key = er.exit_reason_key
LEFT JOIN latest_perf lp      ON fe.employee_id = lp.employee_id AND lp.rn = 1
LEFT JOIN latest_eng le       ON fe.employee_id = le.employee_id AND le.rn = 1;

-- 2. Department Attrition Summary View
CREATE OR REPLACE VIEW VW_ATTRITION_SUMMARY AS
SELECT
    dd.department_name,
    dd.department_type,
    COUNT(*) AS total_employees,
    SUM(CASE WHEN fe.attrition_flag = 0 THEN 1 ELSE 0 END) AS active_headcount,
    SUM(fe.attrition_flag) AS total_leavers,
    ROUND(SUM(fe.attrition_flag) * 100.0 / NULLIF(COUNT(*), 0), 2) AS cumulative_attrition_pct,
    ROUND(AVG(fe.compa_ratio), 3) AS avg_compa_ratio
FROM FACT_EMPLOYMENT fe
JOIN DIM_DEPARTMENT dd ON fe.department_id = dd.department_id
GROUP BY dd.department_name, dd.department_type;

-- 3. Annual Headcount & Attrition Rate View (Average-Headcount Denominator)
CREATE OR REPLACE VIEW VW_ANNUAL_ATTRITION_RATES AS
WITH years AS (
    SELECT 2021 AS yr FROM DUAL UNION ALL
    SELECT 2022 FROM DUAL UNION ALL
    SELECT 2023 FROM DUAL UNION ALL
    SELECT 2024 FROM DUAL UNION ALL
    SELECT 2025 FROM DUAL
)
SELECT
    y.yr AS calendar_year,
    SUM(CASE WHEN dh.full_date <= TO_DATE(y.yr - 1 || '-12-31', 'YYYY-MM-DD')
              AND (dt.full_date IS NULL OR dt.full_date > TO_DATE(y.yr - 1 || '-12-31', 'YYYY-MM-DD'))
             THEN 1 ELSE 0 END) AS opening_headcount,
    SUM(CASE WHEN dh.full_date <= TO_DATE(y.yr || '-12-31', 'YYYY-MM-DD')
              AND (dt.full_date IS NULL OR dt.full_date > TO_DATE(y.yr || '-12-31', 'YYYY-MM-DD'))
             THEN 1 ELSE 0 END) AS closing_headcount,
    SUM(CASE WHEN dt.year_num = y.yr THEN 1 ELSE 0 END) AS leavers,
    SUM(CASE WHEN dt.year_num = y.yr AND ds.termination_type = 'Resignation' THEN 1 ELSE 0 END) AS voluntary_leavers
FROM years y
CROSS JOIN FACT_EMPLOYMENT fe
JOIN DIM_DATE dh              ON fe.hire_date_key = dh.date_key
LEFT JOIN DIM_DATE dt         ON fe.termination_date_key = dt.date_key
JOIN DIM_EMPLOYMENT_STATUS ds ON fe.status_key = ds.status_key
GROUP BY y.yr
ORDER BY y.yr;
