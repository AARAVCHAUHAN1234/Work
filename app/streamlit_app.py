"""
Streamlit Interactive HR Analytics Dashboard — Employee Attrition Analysis.

Reads cleaned CSVs from data/clean/, provides sidebar filters (hire date,
department, job role, campus/region, employment type, manager), renders 4 KPI
cards, 5 interactive Plotly charts, an employee-level table with CSV download,
and data-backed key insights.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Employee Attrition Analysis | Education HR Analytics",
    page_icon="🎓",
    layout="wide",
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"


@st.cache_data
def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load and join cleaned HR datasets."""
    emp = pd.read_csv(CLEAN_DIR / "employees.csv")
    depts = pd.read_csv(CLEAN_DIR / "departments.csv")
    roles = pd.read_csv(CLEAN_DIR / "job_roles.csv")
    reviews = pd.read_csv(CLEAN_DIR / "performance_reviews.csv")
    surveys = pd.read_csv(CLEAN_DIR / "engagement_surveys.csv")
    exits = pd.read_csv(CLEAN_DIR / "exit_interviews.csv")

    emp["hire_date"] = pd.to_datetime(emp["hire_date"])
    emp["termination_date"] = pd.to_datetime(emp["termination_date"], errors="coerce")

    latest_rev = reviews.sort_values("review_year").drop_duplicates("employee_id", keep="last")
    latest_surv = surveys.dropna(subset=["job_satisfaction"]).sort_values("survey_year").drop_duplicates("employee_id", keep="last")

    df = (
        emp.merge(depts, on="department_id", how="left")
        .merge(roles, on="job_role_id", how="left")
        .merge(latest_rev[["employee_id", "performance_rating"]], on="employee_id", how="left")
        .merge(latest_surv[["employee_id", "job_satisfaction", "engagement_score"]], on="employee_id", how="left")
        .merge(exits[["employee_id", "primary_reason", "would_recommend_employer"]], on="employee_id", how="left")
    )
    return df, exits


def compute_annual_trend(df: pd.DataFrame) -> pd.DataFrame:
    """Compute annual attrition rate (%) using average headcount denominator."""
    rows = []
    for yr in range(2021, 2026):
        prev_end = pd.Timestamp(f"{yr - 1}-12-31")
        yr_end = pd.Timestamp(f"{yr}-12-31")
        opening = ((df["hire_date"] <= prev_end) & (df["termination_date"].isna() | (df["termination_date"] > prev_end))).sum()
        closing = ((df["hire_date"] <= yr_end) & (df["termination_date"].isna() | (df["termination_date"] > yr_end))).sum()
        avg_hc = (opening + closing) / 2.0
        yr_leavers = df[df["termination_date"].dt.year == yr]
        leavers = len(yr_leavers)
        vol = (yr_leavers["termination_type"] == "Resignation").sum()
        rows.append({
            "Year": yr,
            "Overall Attrition %": round(leavers / avg_hc * 100, 2) if avg_hc > 0 else 0.0,
            "Voluntary Attrition %": round(vol / avg_hc * 100, 2) if avg_hc > 0 else 0.0,
            "Leavers": int(leavers),
        })
    return pd.DataFrame(rows)


def main() -> None:
    df, _ = load_data()

    st.title("🎓 Employee Attrition Analysis — Education Sector HR Analytics")
    st.caption(
        "Data Source: Synthetic multi-campus education institution HR dataset (2021–2025, SEED=42). "
        "All records are fictional and protected attributes are excluded from individual-level tables."
    )

    # =========================================================================
    # SIDEBAR FILTERS
    # =========================================================================
    st.sidebar.header("Dashboard Filters")

    min_hire = df["hire_date"].min().date()
    max_hire = df["hire_date"].max().date()
    hire_range = st.sidebar.date_input("Hire Date Range", value=(min_hire, max_hire), min_value=min_hire, max_value=max_hire)

    dept_opts = sorted(df["department_name"].dropna().unique())
    sel_depts = st.sidebar.multiselect("Department", dept_opts, default=dept_opts)

    role_opts = sorted(df["job_role_title"].dropna().unique())
    sel_roles = st.sidebar.multiselect("Job Role", role_opts, default=role_opts)

    campus_opts = sorted(df["campus"].dropna().unique())
    sel_campuses = st.sidebar.multiselect("Campus", campus_opts, default=campus_opts)

    region_opts = sorted(df["region"].dropna().unique())
    sel_regions = st.sidebar.multiselect("Region", region_opts, default=region_opts)

    emp_type_opts = sorted(df["employment_type"].dropna().unique())
    sel_emp_types = st.sidebar.multiselect("Employment Type", emp_type_opts, default=emp_type_opts)

    mgr_opts = ["All Managers"] + sorted(df["manager_id"].dropna().unique())
    sel_mgr = st.sidebar.selectbox("Manager ID", mgr_opts, index=0)

    # Apply filters
    start_dt = pd.Timestamp(hire_range[0]) if isinstance(hire_range, (list, tuple)) and len(hire_range) >= 1 else pd.Timestamp(min_hire)
    end_dt = pd.Timestamp(hire_range[1]) if isinstance(hire_range, (list, tuple)) and len(hire_range) == 2 else pd.Timestamp(max_hire)

    fdf = df[
        (df["hire_date"] >= start_dt)
        & (df["hire_date"] <= end_dt)
        & (df["department_name"].isin(sel_depts))
        & (df["job_role_title"].isin(sel_roles))
        & (df["campus"].isin(sel_campuses))
        & (df["region"].isin(sel_regions))
        & (df["employment_type"].isin(sel_emp_types))
    ].copy()

    if sel_mgr != "All Managers":
        fdf = fdf[fdf["manager_id"] == sel_mgr]

    if fdf.empty:
        st.warning("No employees match the selected filters. Please broaden your sidebar selections.")
        return

    # =========================================================================
    # 4 KPI CARDS
    # =========================================================================
    current_hc = int((fdf["attrition_flag"] == 0).sum())
    total_leavers = int((fdf["attrition_flag"] == 1).sum())
    vol_leavers = int(((fdf["attrition_flag"] == 1) & (fdf["termination_type"] == "Resignation")).sum())

    ann_df = compute_annual_trend(fdf)
    mean_att_pct = round(float(ann_df["Overall Attrition %"].mean()), 2)
    mean_vol_pct = round(float(ann_df["Voluntary Attrition %"].mean()), 2)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Current Active Headcount", f"{current_hc:,}")
    c2.metric("Total Leavers (2021–2025)", f"{total_leavers:,}")
    c3.metric("Mean Annual Attrition Rate", f"{mean_att_pct:.2f}%")
    c4.metric("Mean Annual Voluntary Rate", f"{mean_vol_pct:.2f}%")

    st.divider()

    # =========================================================================
    # INTERACTIVE PLOTLY CHARTS
    # =========================================================================
    col_l, col_r = st.columns(2)

    with col_l:
        fig_trend = px.line(
            ann_df,
            x="Year",
            y=["Overall Attrition %", "Voluntary Attrition %"],
            markers=True,
            title="Annual Overall vs. Voluntary Attrition Rate (2021–2025)",
        )
        fig_trend.update_layout(yaxis_title="Attrition Rate (%)", legend_title="Metric")
        st.plotly_chart(fig_trend, width="stretch")

    with col_r:
        dept_grp = (
            fdf.groupby("department_name", as_index=False)
            .agg(total=("employee_id", "count"), active=("attrition_flag", lambda s: (s == 0).sum()), leavers=("attrition_flag", "sum"))
        )
        dept_grp["Attrition Rate %"] = (dept_grp["leavers"] / ((dept_grp["total"] + dept_grp["active"]) / 2.0) * 100).round(2)
        dept_grp = dept_grp.sort_values("Attrition Rate %", ascending=True)
        fig_dept = px.bar(
            dept_grp,
            y="department_name",
            x="Attrition Rate %",
            orientation="h",
            color="Attrition Rate %",
            color_continuous_scale="Blues",
            title="Attrition Rate by Department (Avg Headcount Basis)",
        )
        fig_dept.update_layout(yaxis_title="", coloraxis_showscale=False)
        st.plotly_chart(fig_dept, width="stretch")

    col_l2, col_r2 = st.columns(2)

    with col_l2:
        fdf["Overtime"] = np.where(fdf["overtime_flag"] == 1, "Overtime", "No Overtime")
        fdf["Satisfaction Band"] = pd.cut(
            fdf["job_satisfaction"], bins=[0, 2, 3, 4], labels=["Low (1-2)", "Medium (3)", "High (4)"]
        ).astype(object).fillna("Missing Survey")
        ot_sat = fdf.groupby(["Satisfaction Band", "Overtime"], as_index=False)["attrition_flag"].mean()
        ot_sat["Leaver Share %"] = (ot_sat["attrition_flag"] * 100).round(2)
        fig_ot = px.bar(
            ot_sat,
            x="Satisfaction Band",
            y="Leaver Share %",
            color="Overtime",
            barmode="group",
            title="Leaver Share (%) by Job Satisfaction & Overtime",
        )
        st.plotly_chart(fig_ot, width="stretch")

    with col_r2:
        exit_counts = fdf["primary_reason"].dropna().value_counts().reset_index()
        exit_counts.columns = ["Primary Exit Reason", "Count"]
        if not exit_counts.empty:
            fig_exit = px.bar(
                exit_counts.sort_values("Count", ascending=True),
                y="Primary Exit Reason",
                x="Count",
                orientation="h",
                title="Exit Interview Primary Reasons",
            )
            st.plotly_chart(fig_exit, width="stretch")
        else:
            st.info("No exit interview records for the current filter selection.")

    fig_tenure = px.histogram(
        fdf,
        x="tenure_years",
        color=np.where(fdf["attrition_flag"] == 1, "Leaver", "Stayer"),
        nbins=30,
        barmode="overlay",
        opacity=0.65,
        title="Tenure Distribution: Leavers vs. Stayers (Years)",
        labels={"color": "Group", "tenure_years": "Tenure (Years)"},
    )
    st.plotly_chart(fig_tenure, width="stretch")

    st.divider()

    # =========================================================================
    # KEY INSIGHTS SECTION
    # =========================================================================
    st.subheader("Key Analytical Insights (Filtered Selection)")
    ot_r = fdf.loc[fdf["overtime_flag"] == 1, "attrition_flag"].mean() * 100
    no_ot_r = fdf.loc[fdf["overtime_flag"] == 0, "attrition_flag"].mean() * 100
    rev_leavers = fdf[(fdf["attrition_flag"] == 1) & (fdf["performance_rating"].notna())]
    reg_pct = (rev_leavers["performance_rating"] >= 4).mean() * 100 if len(rev_leavers) > 0 else 0.0
    promo_stag = (fdf.loc[fdf["attrition_flag"] == 0, "years_since_last_promotion"] >= 3).mean() * 100 if current_hc > 0 else 0.0

    i1, i2, i3 = st.columns(3)
    i1.info(f"**Overtime Gap:** {ot_r - no_ot_r:+.1f} pp ({ot_r:.1f}% OT vs {no_ot_r:.1f}% No-OT)")
    i2.warning(f"**Regretted Attrition:** {reg_pct:.1f}% of reviewed leavers had rating ≥ 4")
    i3.info(f"**Promotion Stagnation:** {promo_stag:.1f}% of active staff ≥ 3 yrs without promotion")

    # =========================================================================
    # EMPLOYEE-LEVEL TABLE & DOWNLOAD (NO SENSITIVE PROTECTED FIELDS)
    # =========================================================================
    st.subheader("Filtered Employee Records")
    display_cols = [
        "employee_id", "employee_name", "department_name", "job_role_title",
        "campus", "region", "employment_type", "hire_date", "employment_status",
        "tenure_years", "overtime_flag", "compa_ratio", "years_since_last_promotion", "attrition_flag",
    ]
    table_df = fdf[display_cols].copy()
    table_df["hire_date"] = table_df["hire_date"].dt.strftime("%Y-%m-%d")
    st.dataframe(table_df.head(500), width="stretch", hide_index=True)

    csv_bytes = table_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Filtered Data as CSV",
        data=csv_bytes,
        file_name="filtered_employee_attrition.csv",
        mime="text/csv",
    )


if __name__ == "__main__":
    main()
