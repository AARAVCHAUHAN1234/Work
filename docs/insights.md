# Key Insights & Business Recommendations

> **Synthetic Data Disclaimer:** All findings below are computed from the cleaned synthetic dataset (`data/clean/`, seed `42`) modeling a fictional multi-campus education institution group (2021–2025). These figures describe relationships engineered into the synthetic data and are **not** real-world empirical facts about any actual institution.

---

## 1. Five Data-Driven Findings

1. **Steady Year-over-Year Rise in Attrition:** Annual attrition rose from **6.27%** in 2021 (305 leavers / 4,866.0 avg headcount) to **13.24%** in 2025 (844 leavers / 6,373.5 avg headcount), yielding a 5-year mean annual attrition rate of **8.90%** (mean annual retention rate: **91.10%**). Voluntary resignations accounted for **61.77%** of all departures (1,635 of 2,647 total leavers).
2. **Academic Departments & Early-Career Roles Face Steepest Turnover:** Across the 5-year window, **Engineering (38.27%)** and **Sciences (37.83%)** recorded the highest departmental attrition rates, compared to **Human Resources (28.43%)** and **Finance and Accounts (30.35%)**. By role, **Research Associates (43.34%)** and **Teaching Assistants (42.52%)** had the highest attrition rates.
3. **Overtime & Low Job Satisfaction Compound Attrition:** Employees working regular overtime experienced an attrition rate of **41.10%** vs. **25.40%** for non-overtime staff—an **overtime attrition gap of +15.70 percentage points**. Concurrently, leavers reported lower average job satisfaction (**2.60** vs. **2.86** for stayers, excluding missing scores).
4. **High Regretted Attrition Among Top Performers:** Among reviewed leavers, **43.10%** held a latest performance rating of **4 or 5**, indicating that nearly half of departing talent were high performers rather than low-performing exits.
5. **Early Tenure Exits & Promotion Stagnation:** **13.64%** of employees hired in the 2021–2024 cohorts left within their first year, and leavers averaged **3.08 years** of tenure (median **2.59 years**) compared to **5.08 years** for active stayers. Furthermore, **36.43%** of active employees have gone **3 or more years** without a promotion.

---

## 2. Five Practical Business Recommendations

1. **Rebalance Academic Workload & Overtime:** Because overtime staff in this dataset leave at **15.70 percentage points** higher rates than non-overtime staff, academic leadership should audit teaching, lab supervision, and examination duties in Engineering and Sciences to cap chronic overtime.
2. **Structured First-Year Onboarding & Mentorship:** To address the **13.64%** first-year attrition rate—especially among Research Associates and Teaching Assistants—implement 30/90/180-day onboarding check-ins, teaching mentorship, and clear role expectations.
3. **Transparent Promotion & Career Progression Tracks:** With **36.43%** of active staff in promotion stagnation (3+ years), establish transparent promotion criteria, annual career-path reviews, and lateral research/leadership fellowships.
4. **Targeted Compensation Band Alignment:** Review roles where leavers exhibit lower compa-ratios (average **0.991** for leavers vs. **1.005** for stayers) and prioritize market adjustments for below-band (`< 0.90`) high performers ahead of academic-year boundary peaks (June–August and December–January).
5. **Managerial Enablement & Coaching:** Use team-level attrition monitoring (controlling for minimum team size >= 15) to pair high-turnover managers with leadership coaching and 360-degree feedback rather than punitive action.

---

## 3. Three Operational Improvements

1. **Standardized HRIS Data Validation at Entry:** Automate date-format enforcement (`YYYY-MM-DD`), mandatory `manager_id` assignment, and `attrition_flag` reconciliation at HRIS entry to eliminate the anomalies observed in `data/raw/`.
2. **Mandatory Exit Interview Capture:** Increase exit interview coverage from ~75% to >95% using an automated digital survey triggered upon notice-period submission.
3. **Quarterly Pulse Surveys:** Supplement annual engagement surveys with lightweight quarterly pulse checks so department heads detect satisfaction drops before annual academic-boundary exits occur.

---

## 4. Three Project Limitations

1. **Synthetic Data & Programmed Drivers:** Patterns reflect the logistic propensity model and random noise in `scripts/generate_data.py` (`seed=42`) rather than real institutional behavior.
2. **Correlational, Not Causal:** Descriptive KPIs, SQL aggregations, and the optional baseline logistic regression (`ROC-AUC = 0.633`) capture associations, not causal proof.
3. **Ethical & Fairness Boundaries:** Protected attributes (`gender`, `age`, `marital_status`) are restricted exclusively to aggregate fairness monitoring and are never used for individual-level prediction or HR decision-making.
