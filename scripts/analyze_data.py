"""
Python KPI Analysis, Visualization, and Baseline Risk Model (Stretch).

Reads cleaned CSVs from data/clean/, computes standardized HR KPIs using
headcount-based denominators, saves reports/kpis.json, generates 7 charts
in reports/charts/, and fits an exploratory Logistic Regression model
(excluding protected attributes) to quantify feature associations.
"""

import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"
REPORTS_DIR = PROJECT_ROOT / "reports"
CHARTS_DIR = REPORTS_DIR / "charts"

sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams["figure.dpi"] = 150
plt.rcParams["axes.titleweight"] = "bold"


def compute_annual_rates(emp: pd.DataFrame) -> list[dict]:
    """Compute opening/closing/average headcount and annual attrition rates for 2021-2025."""
    rows = []
    for yr in range(2021, 2026):
        prev_end = pd.Timestamp(f"{yr - 1}-12-31")
        yr_end = pd.Timestamp(f"{yr}-12-31")

        opening = int(((emp["hire_date"] <= prev_end) & (emp["termination_date"].isna() | (emp["termination_date"] > prev_end))).sum())
        closing = int(((emp["hire_date"] <= yr_end) & (emp["termination_date"].isna() | (emp["termination_date"] > yr_end))).sum())
        avg_hc = (opening + closing) / 2.0

        yr_leavers = emp[emp["termination_date"].dt.year == yr]
        leavers = int(len(yr_leavers))
        vol_leavers = int((yr_leavers["termination_type"] == "Resignation").sum())

        att_rate = round(leavers / avg_hc * 100, 2) if avg_hc > 0 else 0.0
        vol_rate = round(vol_leavers / avg_hc * 100, 2) if avg_hc > 0 else 0.0
        ret_rate = round(100.0 - att_rate, 2)

        rows.append({
            "year": yr,
            "opening_headcount": opening,
            "closing_headcount": closing,
            "average_headcount": round(avg_hc, 1),
            "leavers": leavers,
            "voluntary_leavers": vol_leavers,
            "attrition_rate_pct": att_rate,
            "voluntary_attrition_rate_pct": vol_rate,
            "retention_rate_pct": ret_rate,
        })
    return rows


def main() -> None:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)

    emp = pd.read_csv(CLEAN_DIR / "employees.csv")
    depts = pd.read_csv(CLEAN_DIR / "departments.csv")
    roles = pd.read_csv(CLEAN_DIR / "job_roles.csv")
    reviews = pd.read_csv(CLEAN_DIR / "performance_reviews.csv")
    surveys = pd.read_csv(CLEAN_DIR / "engagement_surveys.csv")
    exits = pd.read_csv(CLEAN_DIR / "exit_interviews.csv")

    emp["hire_date"] = pd.to_datetime(emp["hire_date"])
    emp["termination_date"] = pd.to_datetime(emp["termination_date"], errors="coerce")

    # Join department & job role metadata
    emp = emp.merge(depts, on="department_id", how="left").merge(roles, on="job_role_id", how="left")

    # Latest performance review & latest non-null job satisfaction per employee
    latest_rev = reviews.sort_values("review_year").drop_duplicates("employee_id", keep="last")
    latest_surv = surveys.dropna(subset=["job_satisfaction"]).sort_values("survey_year").drop_duplicates("employee_id", keep="last")

    emp = emp.merge(latest_rev[["employee_id", "performance_rating"]], on="employee_id", how="left")
    emp = emp.merge(latest_surv[["employee_id", "job_satisfaction", "work_life_balance", "engagement_score"]], on="employee_id", how="left")

    # =========================================================================
    # 1. KPI CALCULATIONS
    # =========================================================================
    total_employees = int(len(emp))
    current_headcount = int((emp["attrition_flag"] == 0).sum())
    total_leavers = int((emp["attrition_flag"] == 1).sum())
    voluntary_leavers = int(((emp["attrition_flag"] == 1) & (emp["termination_type"] == "Resignation")).sum())

    annual_rates = compute_annual_rates(emp)
    mean_annual_attrition = round(float(np.mean([r["attrition_rate_pct"] for r in annual_rates])), 2)
    mean_annual_voluntary = round(float(np.mean([r["voluntary_attrition_rate_pct"] for r in annual_rates])), 2)

    # 5-year period average headcount (2020-12-31 opening to 2025-12-31 closing)
    open_2021 = annual_rates[0]["opening_headcount"]
    close_2025 = annual_rates[-1]["closing_headcount"]
    period_avg_hc = (open_2021 + close_2025) / 2.0
    cumulative_period_attrition_pct = round(total_leavers / period_avg_hc * 100, 2)
    cumulative_period_voluntary_pct = round(voluntary_leavers / period_avg_hc * 100, 2)

    leavers_df = emp[emp["attrition_flag"] == 1]
    stayers_df = emp[emp["attrition_flag"] == 0]

    avg_tenure_leavers = round(float(leavers_df["tenure_years"].mean()), 2)
    median_tenure_leavers = round(float(leavers_df["tenure_years"].median()), 2)
    avg_tenure_stayers = round(float(stayers_df["tenure_years"].mean()), 2)

    # Early (first-year) attrition among 2021-2024 hires (full 1-year observation window)
    cohort_21_24 = emp[(emp["hire_date"].dt.year >= 2021) & (emp["hire_date"].dt.year <= 2024)]
    early_leavers_21_24 = cohort_21_24[(cohort_21_24["attrition_flag"] == 1) & (cohort_21_24["tenure_years"] < 1.0)]
    early_attrition_rate = round(len(early_leavers_21_24) / len(cohort_21_24) * 100, 2)

    # Regretted attrition % (leavers with latest performance_rating >= 4 / reviewed leavers)
    reviewed_leavers = leavers_df.dropna(subset=["performance_rating"])
    high_perf_leavers = int((reviewed_leavers["performance_rating"] >= 4).sum())
    regretted_attrition_pct = round(high_perf_leavers / len(reviewed_leavers) * 100, 2)

    # Average job satisfaction: leavers vs stayers
    avg_js_leavers = round(float(leavers_df["job_satisfaction"].dropna().mean()), 2)
    avg_js_stayers = round(float(stayers_df["job_satisfaction"].dropna().mean()), 2)

    # Overtime attrition gap (percentage points on group leaver share)
    ot_rate = float(emp.loc[emp["overtime_flag"] == 1, "attrition_flag"].mean() * 100)
    no_ot_rate = float(emp.loc[emp["overtime_flag"] == 0, "attrition_flag"].mean() * 100)
    overtime_gap_pp = round(ot_rate - no_ot_rate, 2)

    # Compa-ratio & Promotion stagnation
    avg_compa_leavers = round(float(leavers_df["compa_ratio"].mean()), 3)
    avg_compa_stayers = round(float(stayers_df["compa_ratio"].mean()), 3)
    promo_stagnation_rate = round(float((stayers_df["years_since_last_promotion"] >= 3).mean() * 100), 2)

    # Breakdown by department (using avg headcount proxy = (total + active)/2)
    dept_stats = (
        emp.groupby(["department_name", "department_type"], as_index=False)
        .agg(total_records=("employee_id", "count"), active_headcount=("attrition_flag", lambda s: int((s == 0).sum())), leavers=("attrition_flag", "sum"))
    )
    dept_stats["avg_headcount"] = (dept_stats["total_records"] + dept_stats["active_headcount"]) / 2.0
    dept_stats["attrition_rate_pct"] = (dept_stats["leavers"] / dept_stats["avg_headcount"] * 100).round(2)
    dept_stats = dept_stats.sort_values("attrition_rate_pct", ascending=False)

    # Breakdown by job role
    role_stats = (
        emp.groupby(["job_role_title", "job_family", "job_level"], as_index=False)
        .agg(total_records=("employee_id", "count"), active_headcount=("attrition_flag", lambda s: int((s == 0).sum())), leavers=("attrition_flag", "sum"))
    )
    role_stats["avg_headcount"] = (role_stats["total_records"] + role_stats["active_headcount"]) / 2.0
    role_stats["attrition_rate_pct"] = (role_stats["leavers"] / role_stats["avg_headcount"] * 100).round(2)
    role_stats = role_stats.sort_values("attrition_rate_pct", ascending=False)

    # =========================================================================
    # 2. OPTIONAL STRETCH: BASELINE ATTRITION-RISK MODEL (EXPLANATORY ONLY)
    # =========================================================================
    # Strictly exclude protected attributes (gender, age, marital_status)
    model_df = emp.copy()
    model_df["job_satisfaction"] = model_df["job_satisfaction"].fillna(model_df["job_satisfaction"].median())
    num_features = [
        "monthly_income", "compa_ratio", "distance_from_home_km",
        "years_since_last_promotion", "last_salary_hike_percent",
        "overtime_flag", "job_satisfaction", "job_level",
    ]
    cat_features = ["department_type", "employment_type"]

    X = model_df[num_features + cat_features]
    y = model_df["attrition_flag"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)

    pre = ColumnTransformer([
        ("num", StandardScaler(), num_features),
        ("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), cat_features),
    ])
    clf = Pipeline([
        ("prep", pre),
        ("lr", LogisticRegression(class_weight="balanced", max_iter=1000, random_state=42)),
    ])
    clf.fit(X_train, y_train)
    y_pred = clf.predict(X_test)
    y_prob = clf.predict_proba(X_test)[:, 1]

    feature_names = num_features + list(clf.named_steps["prep"].named_transformers_["cat"].get_feature_names_out(cat_features))
    coefs = clf.named_steps["lr"].coef_[0]
    feat_imp = sorted(
        [{"feature": f, "coefficient": round(float(c), 4)} for f, c in zip(feature_names, coefs)],
        key=lambda d: abs(d["coefficient"]),
        reverse=True,
    )

    model_summary = {
        "disclaimer": "Exploratory association model on synthetic data only. Must NOT be used for individual-level HR decisions.",
        "model_type": "LogisticRegression (class_weight='balanced')",
        "precision_leaver": round(float(precision_score(y_test, y_pred)), 3),
        "recall_leaver": round(float(recall_score(y_test, y_pred)), 3),
        "roc_auc": round(float(roc_auc_score(y_test, y_prob)), 3),
        "top_features": feat_imp[:8],
    }

    # Save KPIs JSON
    kpis_payload = {
        "metadata": {
            "data_source": "Synthetic multi-campus education HR dataset (2021-2025)",
            "reference_date": "2025-12-31",
            "denominator_note": "Annual and group attrition rates use average headcount = (opening + closing) / 2.",
        },
        "headline_kpis": {
            "total_employees_all_records": total_employees,
            "current_active_headcount": current_headcount,
            "total_leavers": total_leavers,
            "voluntary_leavers": voluntary_leavers,
            "mean_annual_attrition_rate_pct": mean_annual_attrition,
            "mean_annual_voluntary_attrition_rate_pct": mean_annual_voluntary,
            "mean_annual_retention_rate_pct": round(100.0 - mean_annual_attrition, 2),
            "five_year_period_attrition_rate_pct": cumulative_period_attrition_pct,
            "five_year_period_voluntary_rate_pct": cumulative_period_voluntary_pct,
            "early_first_year_attrition_rate_pct_2021_2024": early_attrition_rate,
            "avg_tenure_leavers_years": avg_tenure_leavers,
            "median_tenure_leavers_years": median_tenure_leavers,
            "avg_tenure_stayers_years": avg_tenure_stayers,
            "regretted_attrition_pct": regretted_attrition_pct,
            "avg_job_satisfaction_leavers": avg_js_leavers,
            "avg_job_satisfaction_stayers": avg_js_stayers,
            "overtime_attrition_rate_pct": round(ot_rate, 2),
            "no_overtime_attrition_rate_pct": round(no_ot_rate, 2),
            "overtime_attrition_gap_pp": overtime_gap_pp,
            "avg_compa_ratio_leavers": avg_compa_leavers,
            "avg_compa_ratio_stayers": avg_compa_stayers,
            "promotion_stagnation_rate_active_pct": promo_stagnation_rate,
        },
        "annual_attrition_trend": annual_rates,
        "attrition_by_department": dept_stats.to_dict(orient="records"),
        "attrition_by_job_role": role_stats.to_dict(orient="records"),
        "baseline_exploratory_model": model_summary,
    }

    with open(REPORTS_DIR / "kpis.json", "w", encoding="utf-8") as f:
        json.dump(kpis_payload, f, indent=2)

    # =========================================================================
    # 3. GENERATE 7 CHARTS IN reports/charts/
    # =========================================================================
    ann_df = pd.DataFrame(annual_rates)

    # Chart 1: Annual Attrition Trend
    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.plot(ann_df["year"], ann_df["attrition_rate_pct"], marker="o", linewidth=2.5, label="Overall Attrition Rate (%)")
    ax.plot(ann_df["year"], ann_df["voluntary_attrition_rate_pct"], marker="s", linewidth=2.2, linestyle="--", label="Voluntary Attrition Rate (%)")
    for _, r in ann_df.iterrows():
        ax.annotate(f"{r['attrition_rate_pct']:.1f}%", (r["year"], r["attrition_rate_pct"]), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=9)
    ax.set_title("Annual Overall vs. Voluntary Attrition Rate (2021–2025)")
    ax.set_xlabel("Calendar Year")
    ax.set_ylabel("Attrition Rate (% of Avg Headcount)")
    ax.set_xticks(ann_df["year"])
    ax.set_ylim(0, max(ann_df["attrition_rate_pct"].max() + 5, 20))
    ax.legend()
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "01_attrition_trend_yearly.png")
    plt.close(fig)

    # Chart 2: Attrition Rate by Department
    fig, ax = plt.subplots(figsize=(9, 5.2))
    d_plot = dept_stats.sort_values("attrition_rate_pct", ascending=True)
    sns.barplot(data=d_plot, y="department_name", x="attrition_rate_pct", hue="department_type", dodge=False, ax=ax)
    for idx, val in enumerate(d_plot["attrition_rate_pct"]):
        ax.text(val + 0.4, idx, f"{val:.1f}%", va="center", fontsize=8.5)
    ax.set_title("Attrition Rate by Department (Average Headcount Basis)")
    ax.set_xlabel("Attrition Rate (%)")
    ax.set_ylabel("Department")
    ax.legend(title="Department Type", loc="lower right")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "02_attrition_by_department.png")
    plt.close(fig)

    # Chart 3: Attrition Rate by Job Role
    fig, ax = plt.subplots(figsize=(9.5, 5.5))
    r_plot = role_stats.sort_values("attrition_rate_pct", ascending=True)
    sns.barplot(data=r_plot, y="job_role_title", x="attrition_rate_pct", hue="job_family", dodge=False, ax=ax)
    for idx, val in enumerate(r_plot["attrition_rate_pct"]):
        ax.text(val + 0.4, idx, f"{val:.1f}%", va="center", fontsize=8.5)
    ax.set_title("Attrition Rate by Job Role and Job Family")
    ax.set_xlabel("Attrition Rate (%)")
    ax.set_ylabel("Job Role")
    ax.legend(title="Job Family", loc="lower right")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "03_attrition_by_job_role.png")
    plt.close(fig)

    # Chart 4: Tenure Distribution: Leavers vs. Stayers
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    emp["status_group"] = np.where(emp["attrition_flag"] == 1, "Leavers (at Exit)", "Stayers (as of 2025-12-31)")
    sns.kdeplot(data=emp, x="tenure_years", hue="status_group", fill=True, common_norm=False, alpha=0.4, ax=ax)
    ax.axvline(avg_tenure_leavers, color="tab:blue", linestyle="--", label=f"Leavers Mean: {avg_tenure_leavers} yrs")
    ax.axvline(avg_tenure_stayers, color="tab:orange", linestyle="--", label=f"Stayers Mean: {avg_tenure_stayers} yrs")
    ax.set_title("Tenure Distribution: Leavers vs. Stayers")
    ax.set_xlabel("Tenure (Years)")
    ax.set_ylabel("Density")
    ax.legend()
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "04_tenure_distribution_leavers_vs_stayers.png")
    plt.close(fig)

    # Chart 5: Exit Reasons Ranking
    exit_counts = exits["primary_reason"].value_counts().reset_index()
    exit_counts.columns = ["primary_reason", "count"]
    fig, ax = plt.subplots(figsize=(8.5, 5.0))
    sns.barplot(data=exit_counts, y="primary_reason", x="count", color="#2b5c8f", ax=ax)
    for idx, val in enumerate(exit_counts["count"]):
        ax.text(val + 5, idx, f"{val:,}", va="center", fontsize=8.5)
    ax.set_title("Primary Exit Reasons Ranked (Exit Interviews)")
    ax.set_xlabel("Number of Exit Interviews")
    ax.set_ylabel("Primary Reason")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "05_exit_reasons_ranking.png")
    plt.close(fig)

    # Chart 6: Attrition Rate by Overtime Status & Satisfaction Band
    emp["overtime_label"] = np.where(emp["overtime_flag"] == 1, "Overtime", "No Overtime")
    emp["satisfaction_band"] = pd.cut(
        emp["job_satisfaction"],
        bins=[0, 2, 3, 4],
        labels=["Low (1-2)", "Medium (3)", "High (4)"],
    ).astype(object).fillna("Missing Survey")
    ot_sat = (
        emp.groupby(["satisfaction_band", "overtime_label"], as_index=False)["attrition_flag"]
        .mean()
    )
    ot_sat["leaver_pct"] = (ot_sat["attrition_flag"] * 100).round(2)
    order_bands = ["Low (1-2)", "Medium (3)", "High (4)", "Missing Survey"]
    fig, ax = plt.subplots(figsize=(8.5, 5.0))
    sns.barplot(data=ot_sat, x="satisfaction_band", y="leaver_pct", hue="overtime_label", order=order_bands, ax=ax)
    ax.set_title("Leaver Share (%) by Job Satisfaction Band & Overtime Status")
    ax.set_xlabel("Latest Job Satisfaction Band")
    ax.set_ylabel("Leaver Share (%)")
    ax.legend(title="Workload")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "06_overtime_and_satisfaction_attrition.png")
    plt.close(fig)

    # Chart 7: Compa-Ratio & Promotion Stagnation vs. Attrition
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    emp["compa_band"] = pd.cut(emp["compa_ratio"], bins=[0, 0.90, 1.05, 5.0], labels=["Below Band (<0.90)", "At Market (0.90-1.05)", "Above Band (>1.05)"])
    c_df = emp.groupby("compa_band", observed=False, as_index=False)["attrition_flag"].mean()
    c_df["leaver_pct"] = c_df["attrition_flag"] * 100
    sns.barplot(data=c_df, x="compa_band", y="leaver_pct", color="#3a7ca5", ax=axes[0])
    axes[0].set_title("Leaver Share by Compa-Ratio Band")
    axes[0].set_xlabel("Compa-Ratio Band")
    axes[0].set_ylabel("Leaver Share (%)")

    emp["promo_band"] = pd.cut(emp["years_since_last_promotion"], bins=[-1, 0, 2, 4, 20], labels=["0 yrs", "1-2 yrs", "3-4 yrs", "5+ yrs"])
    p_df = emp.groupby("promo_band", observed=False, as_index=False)["attrition_flag"].mean()
    p_df["leaver_pct"] = p_df["attrition_flag"] * 100
    sns.barplot(data=p_df, x="promo_band", y="leaver_pct", color="#d96b43", ax=axes[1])
    axes[1].set_title("Leaver Share by Promotion Gap")
    axes[1].set_xlabel("Years Since Last Promotion")
    axes[1].set_ylabel("Leaver Share (%)")

    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "07_compa_ratio_and_promotion_stagnation.png")
    plt.close(fig)

    print("Analysis complete.")
    print(f"  KPIs saved to {REPORTS_DIR / 'kpis.json'}")
    print(f"  7 charts saved to {CHARTS_DIR}")
    print(f"  Mean Annual Attrition Rate: {mean_annual_attrition}% (Voluntary: {mean_annual_voluntary}%)")
    print(f"  Overtime Gap: {overtime_gap_pp} pp | Regretted Attrition: {regretted_attrition_pct}%")


if __name__ == "__main__":
    main()
