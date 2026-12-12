-- =============================================================================
-- Oracle SQL Analytical Queries (12 Business Questions)
-- Target: Oracle Database 19c+
-- =============================================================================

-- -----------------------------------------------------------------------------
-- Query 1: Headcount, Leavers, and Attrition Rate by Department
-- Business Question: Which departments have the highest leaver counts and attrition rates?
-- Explanation: Joins FACT_EMPLOYMENT to DIM_DEPARTMENT, computing active headcount,
--   leavers, and average-headcount-approximated attrition rate ordered highest first.
-- Expected Output: department_name, department_type, total_records, active_headcount, leavers, avg_headcount, attrition_rate_pct
-- -----------------------------------------------------------------------------
SELECT
    dd.department_name,
    dd.department_type,
    COUNT(*) AS total_records,
    SUM(CASE WHEN fe.attrition_flag = 0 THEN 1 ELSE 0 END) AS active_headcount,
    SUM(fe.attrition_flag) AS leavers,
    ROUND((COUNT(*) + SUM(CASE WHEN fe.attrition_flag = 0 THEN 1 ELSE 0 END)) / 2.0, 1) AS avg_headcount,
    ROUND(
        SUM(fe.attrition_flag) * 100.0 /
        NULLIF((COUNT(*) + SUM(CASE WHEN fe.attrition_flag = 0 THEN 1 ELSE 0 END)) / 2.0, 0),
        2
    ) AS attrition_rate_pct
FROM FACT_EMPLOYMENT fe
JOIN DIM_DEPARTMENT dd ON fe.department_id = dd.department_id
GROUP BY dd.department_name, dd.department_type
ORDER BY attrition_rate_pct DESC;


-- -----------------------------------------------------------------------------
-- Query 2: Attrition Rate by Job Role and Job Level
-- Business Question: Which job roles and seniority levels experience the highest attrition?
-- Explanation: Aggregates FACT_EMPLOYMENT by DIM_JOB_ROLE title, family, and level.
-- Expected Output: job_role_title, job_family, job_level, total_employees, leavers, attrition_rate_pct
-- -----------------------------------------------------------------------------
SELECT
    dr.job_role_title,
    dr.job_family,
    dr.job_level,
    COUNT(*) AS total_employees,
    SUM(fe.attrition_flag) AS leavers,
    ROUND(SUM(fe.attrition_flag) * 100.0 / NULLIF(COUNT(*), 0), 2) AS leaver_share_pct
FROM FACT_EMPLOYMENT fe
JOIN DIM_JOB_ROLE dr ON fe.job_role_id = dr.job_role_id
GROUP BY dr.job_role_title, dr.job_family, dr.job_level
ORDER BY leaver_share_pct DESC, dr.job_level;


-- -----------------------------------------------------------------------------
-- Query 3: Voluntary vs. Involuntary Attrition by Year
-- Business Question: How have voluntary (resignation) and involuntary exits trended by year?
-- Explanation: Uses DIM_DATE (termination_date_key) and CASE WHEN to split Resignations
--   from other termination types (Termination, Contract End, Retirement) per year.
-- Expected Output: exit_year, total_leavers, voluntary_leavers, involuntary_or_other_leavers, voluntary_share_pct
-- -----------------------------------------------------------------------------
SELECT
    dt.year_num AS exit_year,
    COUNT(*) AS total_leavers,
    SUM(CASE WHEN ds.termination_type = 'Resignation' THEN 1 ELSE 0 END) AS voluntary_leavers,
    SUM(CASE WHEN ds.termination_type <> 'Resignation' THEN 1 ELSE 0 END) AS involuntary_or_other_leavers,
    ROUND(
        SUM(CASE WHEN ds.termination_type = 'Resignation' THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS voluntary_share_pct
FROM FACT_EMPLOYMENT fe
JOIN DIM_DATE dt              ON fe.termination_date_key = dt.date_key
JOIN DIM_EMPLOYMENT_STATUS ds ON fe.status_key = ds.status_key
WHERE fe.attrition_flag = 1
GROUP BY dt.year_num
ORDER BY dt.year_num;


-- -----------------------------------------------------------------------------
-- Query 4: Average Tenure of Leavers vs. Stayers
-- Business Question: How does average and median tenure differ between leavers and active stayers?
-- Explanation: Compares tenure_years (at exit for leavers, at 2025-12-31 for stayers).
-- Expected Output: employee_group, headcount, avg_tenure_years, median_tenure_years
-- -----------------------------------------------------------------------------
SELECT
    CASE WHEN fe.attrition_flag = 1 THEN 'Leavers (at Exit)' ELSE 'Stayers (as of 2025-12-31)' END AS employee_group,
    COUNT(*) AS headcount,
    ROUND(AVG(fe.tenure_years), 2) AS avg_tenure_years,
    ROUND(MEDIAN(fe.tenure_years), 2) AS median_tenure_years
FROM FACT_EMPLOYMENT fe
GROUP BY fe.attrition_flag
ORDER BY fe.attrition_flag;


-- -----------------------------------------------------------------------------
-- Query 5: Attrition by Overtime Status and Job Satisfaction Band
-- Business Question: Are overtime and low job satisfaction linked to higher attrition?
-- Explanation: Uses a CTE to extract each employee's latest non-null job_satisfaction
--   from FACT_ENGAGEMENT, then groups by overtime_flag and satisfaction band.
-- Expected Output: overtime_status, satisfaction_band, employees, leavers, leaver_pct
-- -----------------------------------------------------------------------------
WITH latest_survey AS (
    SELECT employee_id, job_satisfaction,
           ROW_NUMBER() OVER (PARTITION BY employee_id ORDER BY survey_year DESC) AS rn
    FROM FACT_ENGAGEMENT
    WHERE job_satisfaction IS NOT NULL
)
SELECT
    CASE WHEN fe.overtime_flag = 1 THEN 'Overtime' ELSE 'No Overtime' END AS overtime_status,
    CASE
        WHEN ls.job_satisfaction <= 2 THEN 'Low (1-2)'
        WHEN ls.job_satisfaction = 3  THEN 'Medium (3)'
        WHEN ls.job_satisfaction = 4  THEN 'High (4)'
        ELSE 'Missing Survey'
    END AS satisfaction_band,
    COUNT(*) AS employees,
    SUM(fe.attrition_flag) AS leavers,
    ROUND(SUM(fe.attrition_flag) * 100.0 / NULLIF(COUNT(*), 0), 2) AS leaver_pct
FROM FACT_EMPLOYMENT fe
LEFT JOIN latest_survey ls ON fe.employee_id = ls.employee_id AND ls.rn = 1
GROUP BY fe.overtime_flag,
         CASE
             WHEN ls.job_satisfaction <= 2 THEN 'Low (1-2)'
             WHEN ls.job_satisfaction = 3  THEN 'Medium (3)'
             WHEN ls.job_satisfaction = 4  THEN 'High (4)'
             ELSE 'Missing Survey'
         END
ORDER BY overtime_status, satisfaction_band;


-- -----------------------------------------------------------------------------
-- Query 6: Attrition by Age Group and Gender (Fairness Monitoring Only)
-- Business Question: Are there demographic disparities in attrition across age bands or gender?
-- Explanation: Aggregate fairness monitoring across age groups and gender.
-- Expected Output: age_group, gender, employees, leavers, leaver_pct
-- -----------------------------------------------------------------------------
SELECT
    CASE
        WHEN de.age < 30 THEN 'Under 30'
        WHEN de.age BETWEEN 30 AND 39.9 THEN '30-39'
        WHEN de.age BETWEEN 40 AND 49.9 THEN '40-49'
        WHEN de.age BETWEEN 50 AND 59.9 THEN '50-59'
        ELSE '60+'
    END AS age_group,
    de.gender,
    COUNT(*) AS employees,
    SUM(fe.attrition_flag) AS leavers,
    ROUND(SUM(fe.attrition_flag) * 100.0 / NULLIF(COUNT(*), 0), 2) AS leaver_pct
FROM FACT_EMPLOYMENT fe
JOIN DIM_EMPLOYEE de ON fe.employee_id = de.employee_id
GROUP BY
    CASE
        WHEN de.age < 30 THEN 'Under 30'
        WHEN de.age BETWEEN 30 AND 39.9 THEN '30-39'
        WHEN de.age BETWEEN 40 AND 49.9 THEN '40-49'
        WHEN de.age BETWEEN 50 AND 59.9 THEN '50-59'
        ELSE '60+'
    END,
    de.gender
ORDER BY age_group, de.gender;


-- -----------------------------------------------------------------------------
-- Query 7: Compa-Ratio Comparison of Leavers vs. Stayers Within Each Job Level
-- Business Question: Do leavers earn lower compa-ratios than stayers at the same job level?
-- Explanation: Joins FACT_EMPLOYMENT with DIM_JOB_ROLE to compare avg compa_ratio.
-- Expected Output: job_level, status_group, employees, avg_compa_ratio, avg_monthly_income
-- -----------------------------------------------------------------------------
SELECT
    dr.job_level,
    CASE WHEN fe.attrition_flag = 1 THEN 'Leaver' ELSE 'Stayer' END AS status_group,
    COUNT(*) AS employees,
    ROUND(AVG(fe.compa_ratio), 3) AS avg_compa_ratio,
    ROUND(AVG(fe.monthly_income), 2) AS avg_monthly_income
FROM FACT_EMPLOYMENT fe
JOIN DIM_JOB_ROLE dr ON fe.job_role_id = dr.job_role_id
GROUP BY dr.job_level, fe.attrition_flag
ORDER BY dr.job_level, status_group;


-- -----------------------------------------------------------------------------
-- Query 8: Early Attrition (First-Year Leavers) by Hire Cohort
-- Business Question: What percentage of each annual hire cohort leaves within their first year?
-- Explanation: Groups by hire year (2021-2025) and counts leavers with tenure_years < 1.0.
-- Expected Output: hire_cohort_year, cohort_hires, first_year_leavers, early_attrition_pct
-- -----------------------------------------------------------------------------
SELECT
    dh.year_num AS hire_cohort_year,
    COUNT(*) AS cohort_hires,
    SUM(CASE WHEN fe.attrition_flag = 1 AND fe.tenure_years < 1.0 THEN 1 ELSE 0 END) AS first_year_leavers,
    ROUND(
        SUM(CASE WHEN fe.attrition_flag = 1 AND fe.tenure_years < 1.0 THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS early_attrition_pct
FROM FACT_EMPLOYMENT fe
JOIN DIM_DATE dh ON fe.hire_date_key = dh.date_key
WHERE dh.year_num BETWEEN 2021 AND 2025
GROUP BY dh.year_num
ORDER BY dh.year_num;


-- -----------------------------------------------------------------------------
-- Query 9: Exit-Reason Ranking Using RANK(), Overall and Per Department
-- Business Question: What are the top exit reasons overall and within each department?
-- Explanation: Uses CTEs and RANK() window function partitioned by department_name.
-- Expected Output: department_name, primary_reason, exit_count, dept_rank, overall_exit_count
-- -----------------------------------------------------------------------------
WITH dept_reasons AS (
    SELECT
        dd.department_name,
        er.primary_reason,
        COUNT(*) AS exit_count
    FROM FACT_EMPLOYMENT fe
    JOIN DIM_DEPARTMENT dd   ON fe.department_id = dd.department_id
    JOIN DIM_EXIT_REASON er  ON fe.exit_reason_key = er.exit_reason_key
    WHERE fe.attrition_flag = 1
    GROUP BY dd.department_name, er.primary_reason
),
overall_reasons AS (
    SELECT primary_reason, SUM(exit_count) AS overall_exit_count
    FROM dept_reasons
    GROUP BY primary_reason
)
SELECT
    dr.department_name,
    dr.primary_reason,
    dr.exit_count,
    RANK() OVER (PARTITION BY dr.department_name ORDER BY dr.exit_count DESC) AS dept_rank,
    ov.overall_exit_count
FROM dept_reasons dr
JOIN overall_reasons ov ON dr.primary_reason = ov.primary_reason
ORDER BY dr.department_name, dept_rank;


-- -----------------------------------------------------------------------------
-- Query 10: Year-over-Year Attrition Growth Using LAG()
-- Business Question: How did annual attrition rate and leaver count change YoY (2021-2025)?
-- Explanation: Queries VW_ANNUAL_ATTRITION_RATES and applies LAG() to compute YoY delta.
-- Expected Output: calendar_year, avg_headcount, leavers, attrition_rate_pct, prev_year_rate_pct, yoy_change_pp
-- -----------------------------------------------------------------------------
WITH annual_rates AS (
    SELECT
        calendar_year,
        ROUND((opening_headcount + closing_headcount) / 2.0, 1) AS avg_headcount,
        leavers,
        ROUND(leavers * 100.0 / NULLIF((opening_headcount + closing_headcount) / 2.0, 0), 2) AS attrition_rate_pct
    FROM VW_ANNUAL_ATTRITION_RATES
)
SELECT
    calendar_year,
    avg_headcount,
    leavers,
    attrition_rate_pct,
    LAG(attrition_rate_pct) OVER (ORDER BY calendar_year) AS prev_year_rate_pct,
    ROUND(attrition_rate_pct - LAG(attrition_rate_pct) OVER (ORDER BY calendar_year), 2) AS yoy_change_pp
FROM annual_rates
ORDER BY calendar_year;


-- -----------------------------------------------------------------------------
-- Query 11: Managers with High-Attrition Teams (HAVING, Minimum Team Size >= 15)
-- Business Question: Which managers' teams show unusually high attrition rates?
-- Explanation: Filters out UNKNOWN manager and teams < 15 using HAVING, ranking top 15.
-- Expected Output: manager_id, manager_name, team_size, leavers, team_attrition_pct
-- -----------------------------------------------------------------------------
SELECT
    dm.manager_id,
    dm.manager_name,
    COUNT(*) AS team_size,
    SUM(fe.attrition_flag) AS leavers,
    ROUND(SUM(fe.attrition_flag) * 100.0 / NULLIF(COUNT(*), 0), 2) AS team_attrition_pct
FROM FACT_EMPLOYMENT fe
JOIN DIM_MANAGER dm ON fe.manager_id = dm.manager_id
WHERE dm.manager_unknown_flag = 0
GROUP BY dm.manager_id, dm.manager_name
HAVING COUNT(*) >= 15
   AND (SUM(fe.attrition_flag) * 100.0 / COUNT(*)) >= 45.0
ORDER BY team_attrition_pct DESC, leavers DESC
FETCH FIRST 15 ROWS ONLY;


-- -----------------------------------------------------------------------------
-- Query 12: Promotion Stagnation vs. Attrition
-- Business Question: Does waiting 3+ years since the last promotion correlate with higher attrition?
-- Explanation: Groups employees into promotion-gap bands and compares leaver share & avg hike.
-- Expected Output: promotion_gap_band, employees, leavers, leaver_pct, avg_hike_pct
-- -----------------------------------------------------------------------------
SELECT
    CASE
        WHEN fe.years_since_last_promotion = 0 THEN '0 yrs (Recent)'
        WHEN fe.years_since_last_promotion BETWEEN 1 AND 2 THEN '1-2 yrs'
        WHEN fe.years_since_last_promotion BETWEEN 3 AND 4 THEN '3-4 yrs (Stagnant)'
        ELSE '5+ yrs (Severe Stagnation)'
    END AS promotion_gap_band,
    COUNT(*) AS employees,
    SUM(fe.attrition_flag) AS leavers,
    ROUND(SUM(fe.attrition_flag) * 100.0 / NULLIF(COUNT(*), 0), 2) AS leaver_pct,
    ROUND(AVG(fe.last_salary_hike_percent), 2) AS avg_hike_pct
FROM FACT_EMPLOYMENT fe
GROUP BY
    CASE
        WHEN fe.years_since_last_promotion = 0 THEN '0 yrs (Recent)'
        WHEN fe.years_since_last_promotion BETWEEN 1 AND 2 THEN '1-2 yrs'
        WHEN fe.years_since_last_promotion BETWEEN 3 AND 4 THEN '3-4 yrs (Stagnant)'
        ELSE '5+ yrs (Severe Stagnation)'
    END
ORDER BY leaver_pct DESC;
