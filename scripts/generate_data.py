"""
Synthetic HR Dataset Generator for Multi-Campus Education Institution Group (2021-2025).

Generates 6 interconnected CSV files in data/raw/ using a fixed random seed (SEED = 42),
incorporating education-sector seasonality, plausible attrition drivers, and controlled
data-quality defects for downstream cleaning in scripts/clean_data.py.
"""

from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42
N_EMPLOYEES = 9000
REF_START = pd.Timestamp("2021-01-01")
REF_END = pd.Timestamp("2025-12-31")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"


def build_departments() -> pd.DataFrame:
    """Create the 10 education-sector departments."""
    data = [
        ("DEPT_01", "Engineering", "Academic"),
        ("DEPT_02", "Sciences", "Academic"),
        ("DEPT_03", "Management and Humanities", "Academic"),
        ("DEPT_04", "Administration", "Administrative"),
        ("DEPT_05", "Admissions and Student Services", "Support"),
        ("DEPT_06", "Finance and Accounts", "Administrative"),
        ("DEPT_07", "IT Services", "Support"),
        ("DEPT_08", "Human Resources", "Administrative"),
        ("DEPT_09", "Library and Research Support", "Support"),
        ("DEPT_10", "Examination Cell", "Administrative"),
    ]
    return pd.DataFrame(data, columns=["department_id", "department_name", "department_type"])


def build_job_roles() -> pd.DataFrame:
    """Create the 12 education-sector job roles with levels and salary bands (INR/month)."""
    data = [
        ("ROLE_01", "Professor", "Faculty", 5, 130000, 210000),
        ("ROLE_02", "Associate Professor", "Faculty", 4, 95000, 145000),
        ("ROLE_03", "Assistant Professor", "Faculty", 3, 62000, 100000),
        ("ROLE_04", "Teaching Assistant", "Faculty", 1, 28000, 46000),
        ("ROLE_05", "Lab Technician", "Technical", 2, 32000, 55000),
        ("ROLE_06", "Administrative Officer", "Administration", 3, 52000, 88000),
        ("ROLE_07", "Student Counsellor", "Student Support", 2, 38000, 65000),
        ("ROLE_08", "Librarian", "Student Support", 3, 48000, 80000),
        ("ROLE_09", "IT Support Engineer", "Technical", 2, 36000, 62000),
        ("ROLE_10", "HR Executive", "Administration", 2, 38000, 66000),
        ("ROLE_11", "Accounts Executive", "Administration", 2, 36000, 64000),
        ("ROLE_12", "Research Associate", "Research", 3, 55000, 92000),
    ]
    return pd.DataFrame(
        data,
        columns=[
            "job_role_id",
            "job_role_title",
            "job_family",
            "job_level",
            "salary_band_min",
            "salary_band_max",
        ],
    )


def generate_names(rng: np.random.Generator, n: int) -> list[str]:
    """Generate realistic synthetic employee names."""
    first_names = [
        "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ayaan",
        "Krishna", "Ishaan", "Ananya", "Diya", "Saanvi", "Aadhya", "Kiara", "Myra",
        "Pari", "Riya", "Meera", "Kavya", "Rohan", "Nikhil", "Siddharth", "Rahul",
        "Priya", "Neha", "Pooja", "Sneha", "Vikram", "Karan", "Deepak", "Suresh",
        "Anita", "Sunita", "Rajesh", "Manish", "Shruti", "Swati", "Gaurav", "Amit",
    ]
    last_names = [
        "Sharma", "Verma", "Gupta", "Patel", "Singh", "Kumar", "Nair", "Iyer",
        "Reddy", "Rao", "Joshi", "Kulkarni", "Mehta", "Malhotra", "Kapoor", "Bose",
        "Das", "Chatterjee", "Banerjee", "Menon", "Pillai", "Agarwal", "Bhat", "Saxena",
    ]
    f_idx = rng.integers(0, len(first_names), size=n)
    l_idx = rng.integers(0, len(last_names), size=n)
    return [f"{first_names[f]} {last_names[l]}" for f, l in zip(f_idx, l_idx)]


def pick_seasonal_exit_date(
    rng: np.random.Generator, hire_date: pd.Timestamp, term_type: str
) -> pd.Timestamp:
    """
    Pick a realistic termination date between max(hire_date + 30d, 2021-01-01) and 2025-12-31.
    Resignations and Contract Ends peak around academic-year boundaries (Jun-Aug, Dec-Jan).
    """
    earliest = max(hire_date + pd.Timedelta(days=35), REF_START)
    if earliest >= REF_END:
        return REF_END - pd.Timedelta(days=int(rng.integers(1, 15)))

    # Choose year proportionally across 2021-2025
    possible_years = list(range(earliest.year, 2026))
    year = int(rng.choice(possible_years))

    if term_type in ("Resignation", "Contract End") and rng.random() < 0.65:
        # Academic boundary months: Jun(6), Jul(7), Aug(8), Dec(12), Jan(1)
        month = int(rng.choice([6, 7, 8, 12, 1], p=[0.24, 0.24, 0.16, 0.20, 0.16]))
    else:
        month = int(rng.integers(1, 13))

    day = int(rng.integers(1, 29))
    candidate = pd.Timestamp(year=year, month=month, day=day)
    if candidate < earliest:
        candidate = earliest + pd.Timedelta(days=int(rng.integers(1, 90)))
    if candidate > REF_END:
        candidate = REF_END - pd.Timedelta(days=int(rng.integers(0, 30)))
    return candidate


def format_mixed_date(rng: np.random.Generator, dt: pd.Timestamp) -> str:
    """Format a date cleanly most of the time, with occasional alternate formats."""
    if pd.isna(dt):
        return ""
    r = rng.random()
    if r < 0.96:
        return dt.strftime("%Y-%m-%d")
    elif r < 0.975:
        return dt.strftime("%d/%m/%Y")
    elif r < 0.99:
        return dt.strftime("%m-%d-%Y")
    else:
        return dt.strftime("%d-%b-%Y")


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)

    departments_df = build_departments()
    job_roles_df = build_job_roles()

    campuses = [
        ("North Campus", "North"),
        ("South Campus", "South"),
        ("City Central Campus", "Central"),
        ("West Tech Campus", "West"),
        ("School Wing", "Central"),
    ]
    campus_probs = [0.28, 0.24, 0.22, 0.16, 0.10]

    # Department -> typical job role mapping weights
    dept_ids = departments_df["department_id"].tolist()
    dept_probs = [0.22, 0.14, 0.14, 0.09, 0.09, 0.07, 0.08, 0.05, 0.07, 0.05]

    role_ids = job_roles_df["job_role_id"].tolist()
    role_map = job_roles_df.set_index("job_role_id").to_dict("index")

    academic_depts = {"DEPT_01", "DEPT_02", "DEPT_03"}
    academic_role_probs = [0.10, 0.18, 0.36, 0.14, 0.10, 0.02, 0.01, 0.01, 0.01, 0.00, 0.00, 0.07]
    support_role_probs = [0.00, 0.00, 0.00, 0.00, 0.14, 0.22, 0.16, 0.12, 0.16, 0.08, 0.10, 0.02]

    emp_ids = [f"EMP_{i:05d}" for i in range(1, N_EMPLOYEES + 1)]
    emp_names = generate_names(rng, N_EMPLOYEES)

    genders = rng.choice(["Male", "Female", "Non-Binary"], size=N_EMPLOYEES, p=[0.52, 0.46, 0.02])
    marital_statuses = rng.choice(["Married", "Single", "Divorced"], size=N_EMPLOYEES, p=[0.58, 0.37, 0.05])
    education_levels = rng.choice(
        ["Bachelor's", "Master's", "PhD", "Diploma"],
        size=N_EMPLOYEES,
        p=[0.26, 0.44, 0.24, 0.06],
    )

    # Assign departments and roles
    emp_depts = rng.choice(dept_ids, size=N_EMPLOYEES, p=dept_probs)
    emp_roles = []
    for d in emp_depts:
        probs = academic_role_probs if d in academic_depts else support_role_probs
        emp_roles.append(rng.choice(role_ids, p=probs))

    # Assign campuses and regions
    campus_indices = rng.choice(len(campuses), size=N_EMPLOYEES, p=campus_probs)
    emp_campuses = [campuses[i][0] for i in campus_indices]
    emp_regions = [campuses[i][1] for i in campus_indices]

    # Employment type (Contract/Part-time more common in Teaching Assistant & Research)
    emp_types = []
    for r in emp_roles:
        if r in ("ROLE_04", "ROLE_12"):
            emp_types.append(rng.choice(["Full-time", "Part-time", "Contract"], p=[0.45, 0.20, 0.35]))
        else:
            emp_types.append(rng.choice(["Full-time", "Part-time", "Contract"], p=[0.78, 0.08, 0.14]))

    # Hire dates: 2016-01-01 to 2025-10-31 (so 2021 has realistic opening headcount)
    hire_start = pd.Timestamp("2016-01-01")
    hire_end = pd.Timestamp("2025-10-31")
    hire_days_range = (hire_end - hire_start).days
    hire_dates = [
        hire_start + pd.Timedelta(days=int(d))
        for d in rng.integers(0, hire_days_range, size=N_EMPLOYEES)
    ]

    # Ages & DOBs (between 22 and 65 at hire/reference)
    ages_at_ref = rng.integers(23, 66, size=N_EMPLOYEES)
    dobs = [
        REF_END - pd.Timedelta(days=int(a * 365.25 + rng.integers(0, 365)))
        for a in ages_at_ref
    ]

    # Managers: senior employees (level >= 3) hired before 2022 form the manager pool
    manager_pool_idx = [
        i for i in range(N_EMPLOYEES)
        if role_map[emp_roles[i]]["job_level"] >= 3 and hire_dates[i] <= pd.Timestamp("2021-12-31")
    ]
    manager_pool = [emp_ids[i] for i in manager_pool_idx]
    # Flag ~8% of managers as high-turnover managers
    high_turnover_managers = set(
        rng.choice(manager_pool, size=max(10, int(0.08 * len(manager_pool))), replace=False)
    )

    emp_managers = []
    for i in range(N_EMPLOYEES):
        if emp_ids[i] in manager_pool and rng.random() < 0.12:
            # Top-level directors/professors reporting to board/dean
            emp_managers.append(rng.choice(manager_pool))
        else:
            mgr = rng.choice(manager_pool)
            if mgr == emp_ids[i]:
                mgr = manager_pool[0] if manager_pool[0] != emp_ids[i] else manager_pool[1]
            emp_managers.append(mgr)

    # Compensation, distance, overtime, promotion gap
    monthly_incomes = []
    compa_ratios = []
    for r in emp_roles:
        b_min = role_map[r]["salary_band_min"]
        b_max = role_map[r]["salary_band_max"]
        b_mid = (b_min + b_max) / 2.0
        # Slight skew around band midpoint
        income = float(np.clip(rng.normal(b_mid, (b_max - b_min) * 0.22), b_min * 0.85, b_max * 1.08))
        income = round(income, -2)
        monthly_incomes.append(income)
        compa_ratios.append(income / b_mid)

    distance_km = np.clip(rng.exponential(scale=12.0, size=N_EMPLOYEES) + 1.0, 1.0, 55.0).round(1)
    overtime_flags = []
    for r in emp_roles:
        p_ot = 0.34 if role_map[r]["job_family"] == "Faculty" else 0.22
        overtime_flags.append(int(rng.random() < p_ot))

    num_prior_employers = rng.integers(0, 6, size=N_EMPLOYEES)
    total_working_years = np.clip((ages_at_ref - 22) - rng.integers(0, 4, size=N_EMPLOYEES), 0, 42)
    years_since_promo = rng.choice([0, 1, 2, 3, 4, 5, 6, 7], size=N_EMPLOYEES, p=[0.20, 0.22, 0.18, 0.14, 0.10, 0.08, 0.05, 0.03])
    last_hike_pct = np.clip(rng.normal(8.5, 3.2, size=N_EMPLOYEES), 2.0, 20.0).round(1)

    # Latent satisfaction & performance to drive realistic attrition
    base_sat = rng.choice([1, 2, 3, 4], size=N_EMPLOYEES, p=[0.12, 0.22, 0.40, 0.26])
    base_perf = rng.choice([1, 2, 3, 4, 5], size=N_EMPLOYEES, p=[0.04, 0.12, 0.46, 0.28, 0.10])

    # Compute attrition propensity (targeting ~12-15% annual, ~35-42% cumulative 5-year leaver share)
    attrition_flags = np.zeros(N_EMPLOYEES, dtype=int)
    termination_dates = [pd.NaT] * N_EMPLOYEES
    termination_types = [""] * N_EMPLOYEES
    employment_statuses = [""] * N_EMPLOYEES

    for i in range(N_EMPLOYEES):
        logit = -1.55
        if overtime_flags[i] == 1:
            logit += 0.65
        if base_sat[i] <= 2:
            logit += 0.75
        if compa_ratios[i] < 0.92:
            logit += 0.55
        if years_since_promo[i] >= 3:
            logit += 0.50
        if emp_types[i] in ("Contract", "Part-time"):
            logit += 0.60
        if distance_km[i] > 25:
            logit += 0.30
        if emp_managers[i] in high_turnover_managers:
            logit += 0.85
        if role_map[emp_roles[i]]["job_family"] == "Faculty" and overtime_flags[i] == 1:
            logit += 0.25
        if ages_at_ref[i] >= 60:
            logit += 0.70
        # Slight noise
        logit += rng.normal(0, 0.35)
        prob = 1.0 / (1.0 + np.exp(-logit))

        if rng.random() < prob:
            attrition_flags[i] = 1
            # Choose termination_type
            if ages_at_ref[i] >= 60 and rng.random() < 0.55:
                t_type = "Retirement"
                e_status = "Retired"
            elif emp_types[i] in ("Contract", "Part-time") and rng.random() < 0.48:
                t_type = "Contract End"
                e_status = "Resigned" if rng.random() < 0.2 else "Terminated"
            elif rng.random() < 0.82:
                t_type = "Resignation"
                e_status = "Resigned"
            else:
                t_type = "Termination"
                e_status = "Terminated"

            t_date = pick_seasonal_exit_date(rng, hire_dates[i], t_type)
            termination_types[i] = t_type
            employment_statuses[i] = e_status
            termination_dates[i] = t_date
        else:
            attrition_flags[i] = 0
            # Active, On Leave, or Notice Period
            r_st = rng.random()
            if r_st < 0.92:
                employment_statuses[i] = "Active"
            elif r_st < 0.965:
                employment_statuses[i] = "On Leave"
            else:
                employment_statuses[i] = "Notice Period"

    employees_df = pd.DataFrame({
        "employee_id": emp_ids,
        "employee_name": emp_names,
        "gender": genders,
        "date_of_birth": [d.strftime("%Y-%m-%d") for d in dobs],
        "marital_status": marital_statuses,
        "education_level": education_levels,
        "department_id": emp_depts,
        "job_role_id": emp_roles,
        "manager_id": emp_managers,
        "campus": emp_campuses,
        "region": emp_regions,
        "employment_type": emp_types,
        "hire_date": [d.strftime("%Y-%m-%d") for d in hire_dates],
        "termination_date": [d.strftime("%Y-%m-%d") if pd.notna(d) else "" for d in termination_dates],
        "termination_type": termination_types,
        "employment_status": employment_statuses,
        "monthly_income": monthly_incomes,
        "distance_from_home_km": distance_km,
        "overtime_flag": overtime_flags,
        "num_prior_employers": num_prior_employers,
        "total_working_years": total_working_years,
        "years_since_last_promotion": years_since_promo,
        "last_salary_hike_percent": last_hike_pct,
        "attrition_flag": attrition_flags,
    })

    # Generate performance_reviews.csv, engagement_surveys.csv, exit_interviews.csv
    # strictly aligned with each employee's employment period (2021-2025)
    reviews = []
    surveys = []
    exits = []
    rev_counter = 1
    surv_counter = 1
    exit_counter = 1

    reason_choices = [
        "Better Compensation", "Career Growth", "Work-Life Balance",
        "Academic Workload", "Manager Issues", "Higher Studies",
        "Relocation", "Contract End", "Retirement", "Personal Reasons",
    ]

    for i in range(N_EMPLOYEES):
        eid = emp_ids[i]
        start_yr = max(2021, hire_dates[i].year)
        end_yr = termination_dates[i].year if pd.notna(termination_dates[i]) else 2025
        if end_yr < start_yr:
            end_yr = start_yr

        for yr in range(start_yr, min(end_yr, 2025) + 1):
            # Performance review (~90% coverage per active year)
            if rng.random() < 0.90:
                perf = int(np.clip(base_perf[i] + rng.choice([-1, 0, 0, 1]), 1, 5))
                goals = round(float(np.clip(50 + perf * 10 + rng.normal(0, 8), 30, 100)), 1)
                train_hrs = int(np.clip(rng.normal(24, 10), 4, 60))
                promoted = int(perf >= 4 and years_since_promo[i] == 0 and rng.random() < 0.35)
                reviews.append((f"REV_{rev_counter:06d}", eid, yr, perf, goals, train_hrs, promoted))
                rev_counter += 1

            # Engagement survey (~85% coverage per active year)
            if rng.random() < 0.85:
                js = int(np.clip(base_sat[i] + rng.choice([-1, 0, 0, 1]), 1, 4))
                wlb = int(np.clip((js - (1 if overtime_flags[i] else 0)) + rng.choice([0, 0, 1]), 1, 4))
                env = int(np.clip(js + rng.choice([-1, 0, 1]), 1, 4))
                mgr_rel = int(np.clip((2 if emp_managers[i] in high_turnover_managers else 3) + rng.choice([-1, 0, 1]), 1, 4))
                eng_score = round(float(np.clip((js + wlb + env + mgr_rel) / 16.0 * 100 + rng.normal(0, 6), 15, 100)), 1)
                surveys.append((f"SURV_{surv_counter:06d}", eid, yr, js, wlb, env, mgr_rel, eng_score))
                surv_counter += 1

        # Exit interview for ~75% of leavers
        if attrition_flags[i] == 1 and rng.random() < 0.75:
            t_type = termination_types[i]
            if t_type == "Retirement":
                primary = "Retirement"
            elif t_type == "Contract End":
                primary = "Contract End"
            elif emp_managers[i] in high_turnover_managers and rng.random() < 0.45:
                primary = "Manager Issues"
            elif role_map[emp_roles[i]]["job_family"] == "Faculty" and overtime_flags[i] == 1 and rng.random() < 0.40:
                primary = "Academic Workload"
            elif compa_ratios[i] < 0.92 and rng.random() < 0.40:
                primary = "Better Compensation"
            else:
                primary = str(rng.choice(reason_choices[:7]))

            sec_candidates = [r for r in reason_choices if r != primary]
            secondary = str(rng.choice(sec_candidates)) if rng.random() < 0.65 else ""
            recommend = "No" if (base_sat[i] <= 2 or primary in ("Manager Issues", "Academic Workload")) and rng.random() < 0.75 else "Yes"
            notice_days = int(rng.choice([15, 30, 45, 60, 90], p=[0.10, 0.45, 0.15, 0.20, 0.10]))
            exits.append((
                f"EXIT_{exit_counter:05d}",
                eid,
                termination_dates[i].strftime("%Y-%m-%d"),
                primary,
                secondary,
                recommend,
                notice_days,
            ))
            exit_counter += 1

    reviews_df = pd.DataFrame(
        reviews,
        columns=["review_id", "employee_id", "review_year", "performance_rating", "goals_achieved_pct", "training_hours", "promoted_flag"],
    )
    surveys_df = pd.DataFrame(
        surveys,
        columns=["survey_id", "employee_id", "survey_year", "job_satisfaction", "work_life_balance", "environment_satisfaction", "manager_relationship", "engagement_score"],
    )
    exits_df = pd.DataFrame(
        exits,
        columns=["exit_id", "employee_id", "exit_date", "primary_reason", "secondary_reason", "would_recommend_employer", "notice_period_days"],
    )

    # =========================================================================
    # INJECT CONTROLLED DATA-QUALITY DEFECTS INTO RAW DATA
    # =========================================================================
    raw_emp = employees_df.copy()

    # 1. Inconsistent attrition_flag encodings (Y/N/Yes/No/1/0)
    raw_emp["attrition_flag"] = raw_emp["attrition_flag"].astype(str)
    mask_yes = raw_emp["attrition_flag"] == "1"
    mask_no = raw_emp["attrition_flag"] == "0"
    yes_idx = raw_emp.index[mask_yes].to_numpy()
    no_idx = raw_emp.index[mask_no].to_numpy()
    raw_emp.loc[rng.choice(yes_idx, size=180, replace=False), "attrition_flag"] = "Yes"
    raw_emp.loc[rng.choice(yes_idx, size=140, replace=False), "attrition_flag"] = "Y"
    raw_emp.loc[rng.choice(no_idx, size=250, replace=False), "attrition_flag"] = "No"
    raw_emp.loc[rng.choice(no_idx, size=200, replace=False), "attrition_flag"] = "N"

    # 2. Missing manager_id (~180 rows)
    miss_mgr_idx = rng.choice(raw_emp.index, size=180, replace=False)
    raw_emp.loc[miss_mgr_idx, "manager_id"] = ""

    # 3. Inconsistent gender & campus labels (casing, abbreviations, whitespace)
    g_idx = rng.choice(raw_emp.index, size=220, replace=False)
    for idx in g_idx[:75]:
        raw_emp.loc[idx, "gender"] = "M" if raw_emp.loc[idx, "gender"] == "Male" else "F"
    for idx in g_idx[75:150]:
        raw_emp.loc[idx, "gender"] = str(raw_emp.loc[idx, "gender"]).lower() + " "
    for idx in g_idx[150:]:
        raw_emp.loc[idx, "campus"] = "  " + str(raw_emp.loc[idx, "campus"]).upper()

    # 4. Mixed date formats in hire_date and termination_date
    for idx in rng.choice(raw_emp.index, size=250, replace=False):
        dt = pd.to_datetime(raw_emp.loc[idx, "hire_date"])
        raw_emp.loc[idx, "hire_date"] = format_mixed_date(rng, dt)
    term_non_empty = raw_emp.index[raw_emp["termination_date"] != ""].to_numpy()
    for idx in rng.choice(term_non_empty, size=min(120, len(term_non_empty)), replace=False):
        dt = pd.to_datetime(raw_emp.loc[idx, "termination_date"])
        raw_emp.loc[idx, "termination_date"] = format_mixed_date(rng, dt)

    # 5. termination_date earlier than hire_date (negative tenure, ~35 rows)
    neg_tenure_idx = rng.choice(term_non_empty, size=35, replace=False)
    for idx in neg_tenure_idx:
        h_dt = pd.to_datetime(raw_emp.loc[idx, "hire_date"], format="mixed")
        raw_emp.loc[idx, "termination_date"] = (h_dt - pd.Timedelta(days=int(rng.integers(15, 180)))).strftime("%Y-%m-%d")

    # 6. Leavers with missing termination_date (~30 rows)
    leaver_no_td = rng.choice(term_non_empty, size=30, replace=False)
    raw_emp.loc[leaver_no_td, "termination_date"] = ""

    # 7. Active employees with a termination_date (~25 rows)
    active_idx = raw_emp.index[raw_emp["employment_status"] == "Active"].to_numpy()
    active_with_td = rng.choice(active_idx, size=25, replace=False)
    for idx in active_with_td:
        raw_emp.loc[idx, "termination_date"] = "2024-07-15"

    # 8. Invalid monthly_income (0 or negative, ~30 rows) and unrealistic ages (<18 or >70, ~25 rows)
    bad_inc_idx = rng.choice(raw_emp.index, size=30, replace=False)
    for idx in bad_inc_idx[:15]:
        raw_emp.loc[idx, "monthly_income"] = 0
    for idx in bad_inc_idx[15:]:
        raw_emp.loc[idx, "monthly_income"] = -abs(float(raw_emp.loc[idx, "monthly_income"]))

    bad_age_idx = rng.choice(raw_emp.index, size=25, replace=False)
    for idx in bad_age_idx[:12]:
        raw_emp.loc[idx, "date_of_birth"] = "2012-05-10"  # under 18
    for idx in bad_age_idx[12:]:
        raw_emp.loc[idx, "date_of_birth"] = "1945-03-20"  # over 70

    # 9. Invalid status or termination_type values (~25 rows)
    bad_stat_idx = rng.choice(raw_emp.index, size=25, replace=False)
    for idx in bad_stat_idx[:13]:
        raw_emp.loc[idx, "employment_status"] = "Unknown_Status"
    for idx in bad_stat_idx[13:]:
        raw_emp.loc[idx, "termination_type"] = "Fired_Invalid"

    # 10. Orphan foreign keys (~20 employee rows + ~15 review/survey rows)
    orphan_emp_idx = rng.choice(raw_emp.index, size=20, replace=False)
    raw_emp.loc[orphan_emp_idx[:10], "department_id"] = "DEPT_999"
    raw_emp.loc[orphan_emp_idx[10:], "job_role_id"] = "ROLE_999"

    # 11. Duplicate employee records (~120 rows)
    dup_rows = raw_emp.sample(n=120, random_state=SEED)
    raw_emp = pd.concat([raw_emp, dup_rows], ignore_index=True)

    # 12. Missing survey scores (~5% of rows) and orphan review/survey rows
    raw_surveys = surveys_df.copy()
    for col in ["job_satisfaction", "work_life_balance", "environment_satisfaction", "manager_relationship"]:
        m_idx = rng.choice(raw_surveys.index, size=int(0.05 * len(raw_surveys)), replace=False)
        raw_surveys.loc[m_idx, col] = np.nan

    orphan_rev = reviews_df.iloc[:8].copy()
    orphan_rev["review_id"] = [f"REV_ORPH_{k}" for k in range(1, 9)]
    orphan_rev["employee_id"] = "EMP_99999"
    raw_reviews = pd.concat([reviews_df, orphan_rev], ignore_index=True)

    orphan_surv = raw_surveys.iloc[:7].copy()
    orphan_surv["survey_id"] = [f"SURV_ORPH_{k}" for k in range(1, 8)]
    orphan_surv["employee_id"] = "EMP_99999"
    raw_surveys = pd.concat([raw_surveys, orphan_surv], ignore_index=True)

    # Save all 6 raw CSVs
    raw_emp.to_csv(RAW_DIR / "employees.csv", index=False)
    departments_df.to_csv(RAW_DIR / "departments.csv", index=False)
    job_roles_df.to_csv(RAW_DIR / "job_roles.csv", index=False)
    raw_reviews.to_csv(RAW_DIR / "performance_reviews.csv", index=False)
    raw_surveys.to_csv(RAW_DIR / "engagement_surveys.csv", index=False)
    exits_df.to_csv(RAW_DIR / "exit_interviews.csv", index=False)

    print(f"Generated raw datasets in {RAW_DIR}:")
    print(f"  employees.csv:           {len(raw_emp):,} rows")
    print(f"  departments.csv:         {len(departments_df):,} rows")
    print(f"  job_roles.csv:           {len(job_roles_df):,} rows")
    print(f"  performance_reviews.csv: {len(raw_reviews):,} rows")
    print(f"  engagement_surveys.csv:  {len(raw_surveys):,} rows")
    print(f"  exit_interviews.csv:     {len(exits_df):,} rows")


if __name__ == "__main__":
    main()
