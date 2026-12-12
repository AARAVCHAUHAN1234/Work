-- =============================================================================
-- Oracle SQL Data Loading & Validation Script
-- Target: Oracle Database 19c+ (run via Oracle SQLcl or SQL*Plus)
-- =============================================================================

-- 1. Populate DIM_DATE (2016-01-01 to 2025-12-31)
DECLARE
    v_dt DATE := DATE '2016-01-01';
BEGIN
    WHILE v_dt <= DATE '2025-12-31' LOOP
        INSERT INTO DIM_DATE (
            date_key, full_date, year_num, quarter_num, month_num, month_name, academic_term
        ) VALUES (
            TO_NUMBER(TO_CHAR(v_dt, 'YYYYMMDD')),
            v_dt,
            EXTRACT(YEAR FROM v_dt),
            TO_NUMBER(TO_CHAR(v_dt, 'Q')),
            EXTRACT(MONTH FROM v_dt),
            TRIM(TO_CHAR(v_dt, 'Month')),
            CASE
                WHEN EXTRACT(MONTH FROM v_dt) BETWEEN 1 AND 5  THEN 'Spring Term'
                WHEN EXTRACT(MONTH FROM v_dt) BETWEEN 6 AND 7  THEN 'Summer Break'
                WHEN EXTRACT(MONTH FROM v_dt) BETWEEN 8 AND 12 THEN 'Fall Term'
            END
        );
        v_dt := v_dt + 1;
    END LOOP;
    COMMIT;
END;
/

-- 2. Staging Tables for Cleaned CSV Ingestion (data/clean/*.csv)
CREATE TABLE STG_EMPLOYEES (
    employee_id                 VARCHAR2(20),
    employee_name               VARCHAR2(100),
    gender                      VARCHAR2(20),
    date_of_birth               VARCHAR2(20),
    marital_status              VARCHAR2(20),
    education_level             VARCHAR2(30),
    department_id               VARCHAR2(20),
    job_role_id                 VARCHAR2(20),
    manager_id                  VARCHAR2(20),
    campus                      VARCHAR2(50),
    region                      VARCHAR2(30),
    employment_type             VARCHAR2(20),
    hire_date                   VARCHAR2(20),
    termination_date            VARCHAR2(20),
    termination_type            VARCHAR2(30),
    employment_status           VARCHAR2(30),
    monthly_income              NUMBER(12,2),
    distance_from_home_km       NUMBER(5,1),
    overtime_flag               NUMBER(1),
    num_prior_employers         NUMBER(3),
    total_working_years         NUMBER(3),
    years_since_last_promotion  NUMBER(3),
    last_salary_hike_percent    NUMBER(5,1),
    attrition_flag              NUMBER(1),
    manager_unknown_flag        NUMBER(1),
    age                         NUMBER(5,1),
    tenure_at_exit_years        NUMBER(6,2),
    tenure_years                NUMBER(6,2),
    compa_ratio                 NUMBER(6,3)
);

CREATE TABLE STG_PERFORMANCE_REVIEWS (
    review_id           VARCHAR2(20),
    employee_id         VARCHAR2(20),
    review_year         NUMBER(4),
    performance_rating  NUMBER(1),
    goals_achieved_pct  NUMBER(5,1),
    training_hours      NUMBER(4),
    promoted_flag       NUMBER(1)
);

CREATE TABLE STG_ENGAGEMENT_SURVEYS (
    survey_id                 VARCHAR2(20),
    employee_id               VARCHAR2(20),
    survey_year               NUMBER(4),
    job_satisfaction          NUMBER(1),
    work_life_balance         NUMBER(1),
    environment_satisfaction  NUMBER(1),
    manager_relationship      NUMBER(1),
    engagement_score          NUMBER(5,1),
    has_missing_scores        NUMBER(1)
);

CREATE TABLE STG_EXIT_INTERVIEWS (
    exit_id                   VARCHAR2(20),
    employee_id               VARCHAR2(20),
    exit_date                 VARCHAR2(20),
    primary_reason            VARCHAR2(50),
    secondary_reason          VARCHAR2(50),
    would_recommend_employer  VARCHAR2(5),
    notice_period_days        NUMBER(3)
);

-- =============================================================================
-- 3. Load Cleaned CSVs via Oracle SQLcl (run in SQLcl from project root):
--    LOAD DIM_DEPARTMENT data/clean/departments.csv
--    LOAD DIM_JOB_ROLE   data/clean/job_roles.csv
--    LOAD STG_EMPLOYEES  data/clean/employees.csv
--    LOAD STG_PERFORMANCE_REVIEWS data/clean/performance_reviews.csv
--    LOAD STG_ENGAGEMENT_SURVEYS  data/clean/engagement_surveys.csv
--    LOAD STG_EXIT_INTERVIEWS     data/clean/exit_interviews.csv
-- =============================================================================

-- 4. Populate Conformed Dimensions from Staging
INSERT INTO DIM_EMPLOYEE (
    employee_id, employee_name, gender, date_of_birth, age,
    marital_status, education_level, employment_type
)
SELECT
    employee_id,
    employee_name,
    gender,
    TO_DATE(date_of_birth, 'YYYY-MM-DD'),
    age,
    marital_status,
    education_level,
    employment_type
FROM STG_EMPLOYEES;

INSERT INTO DIM_MANAGER (manager_id, manager_name, manager_unknown_flag)
SELECT 'UNKNOWN', 'Unknown Manager', 1 FROM DUAL
UNION ALL
SELECT DISTINCT
    s.manager_id,
    NVL(e.employee_name, 'Manager ' || s.manager_id),
    0
FROM STG_EMPLOYEES s
LEFT JOIN STG_EMPLOYEES e ON s.manager_id = e.employee_id
WHERE s.manager_id <> 'UNKNOWN';

INSERT INTO DIM_CAMPUS (campus_name, region)
SELECT DISTINCT campus, region FROM STG_EMPLOYEES;

INSERT INTO DIM_EMPLOYMENT_STATUS (employment_status, termination_type, is_leaver_status)
SELECT DISTINCT
    employment_status,
    termination_type,
    attrition_flag
FROM STG_EMPLOYEES;

INSERT INTO DIM_EXIT_REASON (primary_reason, secondary_reason, would_recommend_employer)
SELECT DISTINCT primary_reason, secondary_reason, would_recommend_employer
FROM STG_EXIT_INTERVIEWS;

-- 5. Populate Fact Tables
INSERT INTO FACT_EMPLOYMENT (
    employee_id, department_id, job_role_id, manager_id, campus_key,
    hire_date_key, termination_date_key, status_key, exit_reason_key,
    tenure_years, monthly_income, compa_ratio, last_salary_hike_percent,
    years_since_last_promotion, distance_from_home_km, attrition_flag, overtime_flag
)
SELECT
    s.employee_id,
    s.department_id,
    s.job_role_id,
    s.manager_id,
    c.campus_key,
    TO_NUMBER(TO_CHAR(TO_DATE(s.hire_date, 'YYYY-MM-DD'), 'YYYYMMDD')),
    CASE WHEN s.termination_date IS NOT NULL
         THEN TO_NUMBER(TO_CHAR(TO_DATE(s.termination_date, 'YYYY-MM-DD'), 'YYYYMMDD'))
         ELSE NULL
    END,
    st.status_key,
    er.exit_reason_key,
    s.tenure_years,
    s.monthly_income,
    s.compa_ratio,
    s.last_salary_hike_percent,
    s.years_since_last_promotion,
    s.distance_from_home_km,
    s.attrition_flag,
    s.overtime_flag
FROM STG_EMPLOYEES s
JOIN DIM_CAMPUS c ON s.campus = c.campus_name
JOIN DIM_EMPLOYMENT_STATUS st
    ON s.employment_status = st.employment_status
   AND NVL(s.termination_type, 'NONE') = NVL(st.termination_type, 'NONE')
LEFT JOIN STG_EXIT_INTERVIEWS xi ON s.employee_id = xi.employee_id
LEFT JOIN DIM_EXIT_REASON er
    ON xi.primary_reason = er.primary_reason
   AND NVL(xi.secondary_reason, 'NONE') = NVL(er.secondary_reason, 'NONE')
   AND xi.would_recommend_employer = er.would_recommend_employer;

INSERT INTO FACT_ENGAGEMENT (
    survey_id, employee_id, department_id, survey_year,
    job_satisfaction, work_life_balance, environment_satisfaction,
    manager_relationship, engagement_score, has_missing_scores
)
SELECT
    sv.survey_id, sv.employee_id, s.department_id, sv.survey_year,
    sv.job_satisfaction, sv.work_life_balance, sv.environment_satisfaction,
    sv.manager_relationship, sv.engagement_score, sv.has_missing_scores
FROM STG_ENGAGEMENT_SURVEYS sv
JOIN STG_EMPLOYEES s ON sv.employee_id = s.employee_id;

INSERT INTO FACT_PERFORMANCE (
    review_id, employee_id, department_id, job_role_id, review_year,
    performance_rating, goals_achieved_pct, training_hours, promoted_flag
)
SELECT
    pr.review_id, pr.employee_id, s.department_id, s.job_role_id, pr.review_year,
    pr.performance_rating, pr.goals_achieved_pct, pr.training_hours, pr.promoted_flag
FROM STG_PERFORMANCE_REVIEWS pr
JOIN STG_EMPLOYEES s ON pr.employee_id = s.employee_id;

COMMIT;

-- 6. Post-Load Validation Checks
SELECT 'DIM_EMPLOYEE' AS table_name, COUNT(*) AS row_cnt FROM DIM_EMPLOYEE
UNION ALL SELECT 'FACT_EMPLOYMENT', COUNT(*) FROM FACT_EMPLOYMENT
UNION ALL SELECT 'FACT_ENGAGEMENT', COUNT(*) FROM FACT_ENGAGEMENT
UNION ALL SELECT 'FACT_PERFORMANCE', COUNT(*) FROM FACT_PERFORMANCE;
