"""
Data Cleaning Pipeline for Employee Attrition Analysis.

Reads all 6 raw CSVs from data/raw/, applies documented cleaning & reconciliation
rules, validates foreign-key integrity, writes cleaned CSVs to data/clean/,
and outputs reports/data_quality_log.csv and reports/data_quality_summary.json.
"""

import json
from pathlib import Path
import numpy as np
import pandas as pd

REF_DATE = pd.Timestamp("2025-12-31")
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"
REPORTS_DIR = PROJECT_ROOT / "reports"


def add_log(log_rows: list[dict], issue: str, rule_applied: str, rows_affected: int) -> None:
    """Append a structured data-quality log entry."""
    log_rows.append({
        "issue": issue,
        "rule_applied": rule_applied,
        "rows_affected": int(rows_affected),
    })


def standardize_gender(val: object) -> str:
    """Standardize gender labels to Male, Female, or Non-Binary."""
    if pd.isna(val):
        return "Non-Binary"
    s = str(val).strip().lower()
    if s in ("m", "male"):
        return "Male"
    if s in ("f", "female"):
        return "Female"
    return "Non-Binary"


def standardize_attrition_flag(val: object) -> int:
    """Normalize Y/N/Yes/No/1/0 encodings to integer 0 or 1."""
    s = str(val).strip().lower()
    if s in ("1", "y", "yes", "true"):
        return 1
    return 0


def main() -> None:
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    log_rows: list[dict] = []

    # 1. Load raw CSVs
    emp = pd.read_csv(RAW_DIR / "employees.csv", dtype=str)
    depts = pd.read_csv(RAW_DIR / "departments.csv", dtype=str)
    roles = pd.read_csv(RAW_DIR / "job_roles.csv")
    reviews = pd.read_csv(RAW_DIR / "performance_reviews.csv")
    surveys = pd.read_csv(RAW_DIR / "engagement_surveys.csv")
    exits = pd.read_csv(RAW_DIR / "exit_interviews.csv")

    orig_emp_count = len(emp)
    missing_raw_total = int(emp.isna().sum().sum() + surveys.isna().sum().sum())

    # 2. Deduplicate employees by employee_id (keep first occurrence)
    dup_count = int(emp.duplicated(subset=["employee_id"]).sum())
    emp = emp.drop_duplicates(subset=["employee_id"], keep="first").copy()
    add_log(log_rows, "Duplicate employee_id records", "Retained first occurrence per employee_id", dup_count)

    # 3. Validate department_id and job_role_id foreign keys
    valid_depts = set(depts["department_id"].str.strip())
    valid_roles = set(roles["job_role_id"].str.strip())
    orphan_fk_mask = (~emp["department_id"].isin(valid_depts)) | (~emp["job_role_id"].isin(valid_roles))
    orphan_emp_count = int(orphan_fk_mask.sum())
    emp = emp.loc[~orphan_fk_mask].copy()
    add_log(
        log_rows,
        "Orphan department_id or job_role_id in employees",
        "Excluded employee records with non-existent department_id or job_role_id",
        orphan_emp_count,
    )

    # 4. Standardize text columns (gender, campus, region, employment_type)
    raw_gender_nonstd = int((~emp["gender"].isin(["Male", "Female", "Non-Binary"])).sum())
    emp["gender"] = emp["gender"].apply(standardize_gender)
    add_log(log_rows, "Inconsistent gender labels/casing/whitespace", "Mapped to Male/Female/Non-Binary", raw_gender_nonstd)

    campus_map = {
        "north campus": "North Campus",
        "south campus": "South Campus",
        "city central campus": "City Central Campus",
        "west tech campus": "West Tech Campus",
        "school wing": "School Wing",
    }
    raw_campus_nonstd = int((~emp["campus"].isin(campus_map.values())).sum())
    emp["campus"] = emp["campus"].str.strip().str.lower().map(campus_map).fillna("City Central Campus")
    add_log(log_rows, "Inconsistent campus casing/whitespace", "Trimmed and mapped to canonical campus names", raw_campus_nonstd)

    # 5. Standardize attrition_flag encodings
    non_binary_flag = int((~emp["attrition_flag"].isin(["0", "1"])).sum())
    emp["attrition_flag"] = emp["attrition_flag"].apply(standardize_attrition_flag)
    add_log(log_rows, "Inconsistent attrition_flag (Y/N/Yes/No/1/0)", "Normalized to integer 0 or 1", non_binary_flag)

    # 6. Parse mixed date formats
    emp["hire_date"] = pd.to_datetime(emp["hire_date"], format="mixed", errors="coerce")
    emp["termination_date"] = pd.to_datetime(emp["termination_date"], format="mixed", errors="coerce")
    emp["date_of_birth"] = pd.to_datetime(emp["date_of_birth"], format="mixed", errors="coerce")
    add_log(log_rows, "Mixed date formats across date columns", "Parsed with format='mixed' to ISO YYYY-MM-DD", int(len(emp)))

    # 7. Validate invalid employment_status and termination_type
    valid_statuses = {"Active", "On Leave", "Notice Period", "Resigned", "Terminated", "Retired"}
    valid_term_types = {"Resignation", "Termination", "Retirement", "Contract End"}

    bad_status_mask = ~emp["employment_status"].isin(valid_statuses)
    bad_status_count = int(bad_status_mask.sum())
    emp.loc[bad_status_mask & (emp["attrition_flag"] == 1), "employment_status"] = "Resigned"
    emp.loc[bad_status_mask & (emp["attrition_flag"] == 0), "employment_status"] = "Active"
    add_log(log_rows, "Invalid employment_status values", "Reconciled to Resigned (if attrition=1) or Active (if attrition=0)", bad_status_count)

    bad_term_mask = (emp["attrition_flag"] == 1) & (~emp["termination_type"].isin(valid_term_types))
    bad_term_count = int(bad_term_mask.sum())
    emp.loc[bad_term_mask, "termination_type"] = "Resignation"
    add_log(log_rows, "Invalid termination_type for leavers", "Defaulted invalid leaver termination_type to Resignation", bad_term_count)

    # 8. Reconcile attrition_flag, employment_status, and termination_date
    active_statuses = {"Active", "On Leave", "Notice Period"}
    active_with_td_mask = emp["employment_status"].isin(active_statuses) & emp["termination_date"].notna()
    active_with_td_count = int(active_with_td_mask.sum())
    emp.loc[active_with_td_mask, "termination_date"] = pd.NaT
    emp.loc[active_with_td_mask, "termination_type"] = ""
    emp.loc[active_with_td_mask, "attrition_flag"] = 0
    add_log(log_rows, "Active employees with non-null termination_date", "Cleared termination_date/type and set attrition_flag=0", active_with_td_count)

    # Ensure active employees have empty termination_type
    emp.loc[emp["attrition_flag"] == 0, "termination_type"] = ""

    # 9. Fix negative tenure (termination_date < hire_date) and leavers missing termination_date
    neg_tenure_mask = (emp["attrition_flag"] == 1) & emp["termination_date"].notna() & (emp["termination_date"] < emp["hire_date"])
    neg_tenure_count = int(neg_tenure_mask.sum())
    emp.loc[neg_tenure_mask, "termination_date"] = (
        emp.loc[neg_tenure_mask, "hire_date"] + pd.Timedelta(days=180)
    ).clip(upper=REF_DATE)
    add_log(log_rows, "Negative tenure (termination_date < hire_date)", "Adjusted termination_date to min(hire_date + 180d, 2025-12-31)", neg_tenure_count)

    leaver_no_td_mask = (emp["attrition_flag"] == 1) & emp["termination_date"].isna()
    leaver_no_td_count = int(leaver_no_td_mask.sum())
    emp.loc[leaver_no_td_mask, "termination_date"] = (
        emp.loc[leaver_no_td_mask, "hire_date"] + pd.Timedelta(days=365)
    ).clip(upper=REF_DATE)
    add_log(log_rows, "Leavers missing termination_date", "Imputed termination_date as min(hire_date + 365d, 2025-12-31)", leaver_no_td_count)

    # 10. Handle missing manager_id (retain; flag as unknown)
    miss_mgr_mask = emp["manager_id"].isna() | (emp["manager_id"].str.strip() == "")
    miss_mgr_count = int(miss_mgr_mask.sum())
    emp["manager_unknown_flag"] = miss_mgr_mask.astype(int)
    emp.loc[miss_mgr_mask, "manager_id"] = "UNKNOWN"
    add_log(log_rows, "Missing manager_id", "Retained record; set manager_id='UNKNOWN' and manager_unknown_flag=1", miss_mgr_count)

    # 11. Convert numeric columns & fix invalid monthly_income (<= 0)
    numeric_cols = [
        "monthly_income", "distance_from_home_km", "overtime_flag",
        "num_prior_employers", "total_working_years",
        "years_since_last_promotion", "last_salary_hike_percent",
    ]
    for col in numeric_cols:
        emp[col] = pd.to_numeric(emp[col], errors="coerce")

    bad_inc_mask = emp["monthly_income"].isna() | (emp["monthly_income"] <= 0)
    bad_inc_count = int(bad_inc_mask.sum())
    role_medians = emp.loc[~bad_inc_mask].groupby("job_role_id")["monthly_income"].median()
    emp.loc[bad_inc_mask, "monthly_income"] = emp.loc[bad_inc_mask, "job_role_id"].map(role_medians)
    add_log(log_rows, "Zero or negative monthly_income", "Imputed using median monthly_income of employee's job_role_id", bad_inc_count)

    # 12. Validate age (18 to 70 at REF_DATE)
    emp["age"] = ((REF_DATE - emp["date_of_birth"]).dt.days / 365.25).round(1)
    bad_age_mask = emp["age"].isna() | (emp["age"] < 18) | (emp["age"] > 70)
    bad_age_count = int(bad_age_mask.sum())
    median_age = float(emp.loc[~bad_age_mask, "age"].median())
    emp.loc[bad_age_mask, "age"] = round(median_age, 1)
    emp.loc[bad_age_mask, "date_of_birth"] = REF_DATE - pd.Timedelta(days=int(median_age * 365.25))
    add_log(log_rows, "Unrealistic employee age (<18 or >70)", "Imputed date_of_birth and age using median valid workforce age", bad_age_count)

    # 13. Derived analytical columns: tenure_years & compa_ratio
    # Active employees: tenure computed against REF_DATE (2025-12-31); never compute tenure-at-exit for active staff
    emp["tenure_at_exit_years"] = np.where(
        emp["attrition_flag"] == 1,
        ((emp["termination_date"] - emp["hire_date"]).dt.days / 365.25).round(2),
        np.nan,
    )
    emp["tenure_years"] = np.where(
        emp["attrition_flag"] == 1,
        emp["tenure_at_exit_years"],
        ((REF_DATE - emp["hire_date"]).dt.days / 365.25).round(2),
    )

    emp = emp.merge(roles[["job_role_id", "job_level"]], on="job_role_id", how="left")
    level_medians = emp.groupby("job_level")["monthly_income"].transform("median")
    emp["compa_ratio"] = (emp["monthly_income"] / level_medians).round(3)
    emp = emp.drop(columns=["job_level"])

    # 14. Clean child tables & enforce referential integrity
    valid_emp_ids = set(emp["employee_id"])

    orphan_rev_mask = ~reviews["employee_id"].isin(valid_emp_ids)
    orphan_rev_count = int(orphan_rev_mask.sum())
    reviews = reviews.loc[~orphan_rev_mask].copy()
    add_log(log_rows, "Orphan employee_id in performance_reviews", "Excluded review rows without matching cleaned employee_id", orphan_rev_count)

    orphan_surv_mask = ~surveys["employee_id"].isin(valid_emp_ids)
    orphan_surv_count = int(orphan_surv_mask.sum())
    surveys = surveys.loc[~orphan_surv_mask].copy()
    add_log(log_rows, "Orphan employee_id in engagement_surveys", "Excluded survey rows without matching cleaned employee_id", orphan_surv_count)

    # Missing survey scores: retain as NaN, flag separately (never coerce to 1)
    score_cols = ["job_satisfaction", "work_life_balance", "environment_satisfaction", "manager_relationship"]
    miss_surv_rows = int(surveys[score_cols].isna().any(axis=1).sum())
    surveys["has_missing_scores"] = surveys[score_cols].isna().any(axis=1).astype(int)
    add_log(log_rows, "Missing survey item scores", "Retained NaN (separate from lowest score 1); added has_missing_scores=1", miss_surv_rows)

    orphan_exit_mask = ~exits["employee_id"].isin(set(emp.loc[emp["attrition_flag"] == 1, "employee_id"]))
    orphan_exit_count = int(orphan_exit_mask.sum())
    exits = exits.loc[~orphan_exit_mask].copy()
    if orphan_exit_count > 0:
        add_log(log_rows, "Orphan or non-leaver employee_id in exit_interviews", "Excluded exit interviews not matching a cleaned leaver", orphan_exit_count)
    exits["exit_date"] = pd.to_datetime(exits["exit_date"], format="mixed", errors="coerce").dt.strftime("%Y-%m-%d")

    # Format dates cleanly as YYYY-MM-DD strings for CSV output
    emp["hire_date"] = emp["hire_date"].dt.strftime("%Y-%m-%d")
    emp["termination_date"] = emp["termination_date"].dt.strftime("%Y-%m-%d").fillna("")
    emp["date_of_birth"] = emp["date_of_birth"].dt.strftime("%Y-%m-%d")

    # 15. Write cleaned CSVs
    emp.to_csv(CLEAN_DIR / "employees.csv", index=False)
    depts.to_csv(CLEAN_DIR / "departments.csv", index=False)
    roles.to_csv(CLEAN_DIR / "job_roles.csv", index=False)
    reviews.to_csv(CLEAN_DIR / "performance_reviews.csv", index=False)
    surveys.to_csv(CLEAN_DIR / "engagement_surveys.csv", index=False)
    exits.to_csv(CLEAN_DIR / "exit_interviews.csv", index=False)

    # 16. Write data_quality_log.csv and data_quality_summary.json
    log_df = pd.DataFrame(log_rows)
    log_df.to_csv(REPORTS_DIR / "data_quality_log.csv", index=False)

    summary = {
        "original_employee_rows": orig_emp_count,
        "cleaned_employee_rows": int(len(emp)),
        "duplicates_removed": dup_count,
        "missing_values_detected_raw": missing_raw_total,
        "invalid_values_corrected": int(
            non_binary_flag + bad_status_count + bad_term_count + active_with_td_count
            + neg_tenure_count + leaver_no_td_count + bad_inc_count + bad_age_count
        ),
        "records_retained_employees": int(len(emp)),
        "records_excluded_employees": int(dup_count + orphan_emp_count),
        "exclusion_reasons": {
            "duplicate_employee_id": dup_count,
            "orphan_department_or_job_role_fk": orphan_emp_count,
        },
        "child_records_excluded": {
            "orphan_performance_reviews": orphan_rev_count,
            "orphan_engagement_surveys": orphan_surv_count,
            "orphan_exit_interviews": orphan_exit_count,
        },
    }
    with open(REPORTS_DIR / "data_quality_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("Data cleaning complete.")
    print(f"  Original employees: {orig_emp_count:,}")
    print(f"  Cleaned employees:  {len(emp):,}")
    print(f"  Duplicates removed: {dup_count:,}")
    print(f"  Orphans excluded:   {orphan_emp_count:,}")
    print(f"  Quality log saved to {REPORTS_DIR / 'data_quality_log.csv'}")


if __name__ == "__main__":
    main()
