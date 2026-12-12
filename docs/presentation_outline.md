# Final Academic Presentation Outline (12 Slides)
## Title: Employee Attrition Analysis — Multi-Campus Education Institution Group

1. **Slide 1 — Title Slide:** Project title, domain (HR Analytics / Education), student details (B.Tech 2nd Year, Data Analytics), tech stack badges (Python, Oracle SQL, Power BI, Streamlit, Jupyter).
2. **Slide 2 — Problem Statement & Objectives:** 3-sentence problem statement, 4 measurable objectives, and 5 core business questions.
3. **Slide 3 — Public Dataset Evaluation & Synthetic Data Design:** Comparison of IBM HR (1,470 rows), Huebner HR (311 rows), and Job Change datasets; why a 9,000-employee multi-campus synthetic dataset (2021–2025) was engineered.
4. **Slide 4 — Data-Quality Engineering (`clean_data.py`):** Summary of 9,120 raw rows -> 8,980 cleaned rows; 120 duplicates removed, 20 orphan FKs excluded, mixed dates, negative tenures, and `data_quality_log.csv`.
5. **Slide 5 — Oracle SQL Star Schema Architecture:** Diagram of `FACT_EMPLOYMENT`, `FACT_ENGAGEMENT`, `FACT_PERFORMANCE` + 8 dimensions (role-playing `DIM_DATE`).
6. **Slide 6 — SQL Analytics Highlights:** Walkthrough of window functions (`RANK()`, `LAG()`), CTEs, and `HAVING` manager-attrition queries (`sql/oracle_queries.sql`).
7. **Slide 7 — Headline KPIs (Headcount-Based Denominators):** 13.76% mean annual attrition, 8.69% voluntary, 18.66% early attrition, 43.21% regretted attrition.
8. **Slide 8 — Organizational Hotspots & Trends:** Charts `01_attrition_trend_yearly.png`, `02_attrition_by_department.png`, and `03_attrition_by_job_role.png`.
9. **Slide 9 — Key Attrition Drivers:** Charts `05_exit_reasons_ranking.png`, `06_overtime_and_satisfaction_attrition.png` (+17.73 pp overtime gap), and `07_compa_ratio_and_promotion_stagnation.png`.
10. **Slide 10 — Interactive Dashboards (Streamlit & Power BI):** Live demo / screenshots of `app/streamlit_app.py` and 3-page Power BI model (`measures.dax`).
11. **Slide 11 — Recommendations, Ethics & Limitations:** 5 retention recommendations, HR data ethics (synthetic only, no individual flight-risk scoring), and limitations.
12. **Slide 12 — Conclusion & Q&A:** Summary of end-to-end skills demonstrated and future enhancements.
