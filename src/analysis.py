"""
Stage 4: Exploratory, Statistical, Qualitative, and Advanced Analytics Module.

Executes:
1. Descriptive & exploratory tables (demographics, cross-tabulations, Wilson 95% CIs).
2. Non-parametric & exact statistical hypothesis tests (Fisher's exact, Mann-Whitney U,
   Kruskal-Wallis, Spearman rho) with explicit assumption checks and effect sizes.
3. Transparent thematic qualitative coding of open-ended improvement & comment texts.
4. Feasibility audit for ordinal/logistic regression & ML, plus transparent composite
   Infrastructure Gap Score (0-4) and Usability Tier segmentation.
5. Exports all tables to `outputs/tables/` and figures to `outputs/figures/`.
"""

from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.proportion import proportion_confint

from data_loader import (
    TABLES_DIR,
    PROCESSED_DIR,
    PROJECT_ROOT,
    ensure_project_dirs,
    load_cleaned_survey,
    load_raw_survey,
    build_source_inventory,
    build_pdf_extracted_datasets,
)
from visualisation import (
    plot_data_quality_overview,
    plot_demographics_and_geography,
    plot_ownership_and_usage,
    plot_infrastructure_barriers,
    plot_gender_maintenance_and_enumerator,
    plot_community_perceptions,
    plot_satisfaction_analysis,
    plot_qualitative_themes,
    plot_solar_adoption_and_satisfaction,
    plot_solar_barriers_and_financials,
    plot_sanitation_report_vs_primary,
)


def wilson_ci(successes: int, total: int, alpha: float = 0.05) -> Tuple[float, float, float]:
    """Return (pct, ci_low_pct, ci_high_pct) using Wilson score interval."""
    if total == 0:
        return (0.0, 0.0, 0.0)
    low, high = proportion_confint(successes, total, alpha=alpha, method="wilson")
    return (round(successes / total * 100, 1), round(low * 100, 1), round(high * 100, 1))


def rank_biserial_from_u(u_stat: float, n1: int, n2: int) -> float:
    """Compute rank-biserial correlation r = 1 - (2U)/(n1*n2) in [-1, 1]."""
    if n1 == 0 or n2 == 0:
        return float("nan")
    return float(1.0 - (2.0 * u_stat) / (n1 * n2))


def cramers_v_2x2(table: np.ndarray) -> float:
    """Compute phi / Cramer's V for a 2x2 table without Yates correction."""
    chi2, _, _, _ = stats.chi2_contingency(table, correction=False)
    n = table.sum()
    return float(np.sqrt(chi2 / n)) if n > 0 else float("nan")


def compute_descriptive_summaries(df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """Compute EDA numeric summaries, categorical distributions, CIs, and key crosstabs."""
    ensure_project_dirs()

    # Numeric summary
    num_rows = []
    for col, label in [
        ("age", "Respondent Age (years)"),
        ("household_size", "Household Size (persons)"),
        ("satisfaction_score", "Overall Satisfaction (1-5)"),
        ("infra_issue_count", "Infrastructure Defect Count (0-4)"),
    ]:
        s = df[col].dropna().astype(float)
        num_rows.append(
            {
                "variable": label,
                "n": int(len(s)),
                "mean": round(float(s.mean()), 2),
                "sd": round(float(s.std(ddof=1)), 2),
                "median": round(float(s.median()), 2),
                "q25": round(float(s.quantile(0.25)), 2),
                "q75": round(float(s.quantile(0.75)), 2),
                "iqr": round(float(s.quantile(0.75) - s.quantile(0.25)), 2),
                "min": round(float(s.min()), 2),
                "max": round(float(s.max()), 2),
            }
        )
    num_summary = pd.DataFrame(num_rows)
    num_summary.to_csv(TABLES_DIR / "eda_numeric_summary.csv", index=False)

    # Key proportion indicators with Wilson 95% CIs
    esi_intact = df[df["has_intact_esi_toilet"] == True]
    any_func = df[df["has_any_functional_toilet"] == True]
    valid_maint = df[df["maintenance_role_status"] == "Valid"]
    valid_safety = df[df["women_safety_status"] != "Not Applicable"]
    valid_clean = df[df["cleanliness_improved_status"] != "Not Applicable"]
    valid_od = df[df["open_defecation_reduced_status"] != "Not Applicable"]
    valid_child = df[df["children_less_sick_status"] != "Not Applicable"]
    valid_preg = df[df["pregnant_elderly_reduced_diff_status"] != "Not Applicable"]
    valid_dis = df[df["disease_reduction_status"] != "Not Applicable"]

    indicators = [
        ("Has any ESI Sughad toilet (incl. 1 demolished)", int(df["esi_toilet_access_clean"].str.startswith("Yes").sum()), len(df)),
        ("Has intact ESI Sughad toilet", len(esi_intact), len(df)),
        ("Has any functional toilet (ESI or personal)", len(any_func), len(df)),
        ("Regular/daily use among intact ESI owners", int((esi_intact["regular_use_binary"] == True).sum()), len(esi_intact)),
        ("Regular/daily use among all ESI-assigned (incl. demolished)", int((df[df["esi_toilet_access_clean"].str.startswith("Yes")]["regular_use_binary"] == True).sum()), int(df["esi_toilet_access_clean"].str.startswith("Yes").sum())),
        ("Manual tank-filling water dependency (all respondents)", int((df["water_connection_type"] == "Manual Tank Filling").sum()), len(df)),
        ("Manual tank-filling water dependency (valid water responses)", int((df["water_connection_type"] == "Manual Tank Filling").sum()), int((df["water_supply_status"] == "Valid").sum())),
        ("Leakage issue mentioned (terrace/tank)", int(df["flag_leakage_issue"].sum()), len(df)),
        ("Drainage or pit/septic issue mentioned", int(df["flag_drainage_or_septic_issue"].sum()), len(df)),
        ("Maintenance attributed specifically to female members (valid responses)", int((valid_maint["maintenance_role_clean"] == "Female Household Members").sum()), len(valid_maint)),
        ("Women & girls feel safer (of applicable)", int((valid_safety["women_safety_clean"] == "Yes").sum()), len(valid_safety)),
        ("Cleanliness improved (incl. caveated yes, of applicable)", int(valid_clean["cleanliness_improved_clean"].str.startswith("Yes").sum()), len(valid_clean)),
        ("Open defecation reduced/stopped (of applicable)", int((valid_od["open_defecation_reduced_clean"] == "Yes").sum()), len(valid_od)),
        ("Children fall sick less often (self-reported, of applicable)", int((valid_child["children_less_sick_clean"] == "Yes").sum()), len(valid_child)),
        ("Pregnant/elderly difficulties reduced (of applicable)", int(valid_preg["pregnant_elderly_reduced_diff_clean"].str.startswith("Yes").sum()), len(valid_preg)),
        ("Reported 5-disease reduction list (of applicable)", int(valid_dis["disease_reduction_clean"].str.startswith("Reported").sum()), len(valid_dis)),
        ("Before toilets: Open defecation (of valid baseline)", int(df["before_defecation_clean"].str.startswith("Open Defecation").sum()), int((df["before_defecation_status"] == "Valid").sum())),
    ]

    prop_rows = []
    for name, k, n in indicators:
        pct, lo, hi = wilson_ci(k, n)
        prop_rows.append(
            {
                "indicator": name,
                "count": k,
                "denominator_n": n,
                "percentage": pct,
                "wilson_95_ci_low": lo,
                "wilson_95_ci_high": hi,
            }
        )
    prop_df = pd.DataFrame(prop_rows)
    prop_df.to_csv(TABLES_DIR / "eda_key_proportions_wilson_ci.csv", index=False)

    # Crosstabs
    ct_own_use = pd.crosstab(df["toilet_ownership_typology"], df["usage_frequency_clean"], margins=True)
    ct_own_use.to_csv(TABLES_DIR / "crosstab_ownership_vs_usage.csv")

    ct_cond_use = pd.crosstab(df["toilet_condition_clean"], df["usage_frequency_clean"], margins=True)
    ct_cond_use.to_csv(TABLES_DIR / "crosstab_condition_vs_usage.csv")

    ct_gender_maint = pd.crosstab(df["gender"], df["maintenance_role_clean"], margins=True)
    ct_gender_maint.to_csv(TABLES_DIR / "crosstab_gender_vs_maintenance.csv")

    ct_enum_maint = pd.crosstab(df["enumerator_coding_pattern"], df["maintenance_role_clean"], margins=True)
    ct_enum_maint.to_csv(TABLES_DIR / "crosstab_enumerator_vs_maintenance.csv")

    ct_enum_dis = pd.crosstab(df["enumerator_coding_pattern"], df["disease_reduction_clean"], margins=True)
    ct_enum_dis.to_csv(TABLES_DIR / "crosstab_enumerator_vs_disease.csv")

    ct_area_infra = (
        df.groupby("area_faliya_clean")
        .agg(
            respondents=("respondent_id", "count"),
            mean_satisfaction=("satisfaction_score", "mean"),
            median_satisfaction=("satisfaction_score", "median"),
            water_or_tap_issues=("flag_water_tank_manual_or_needed", "sum"),
            leakage_issues=("flag_leakage_issue", "sum"),
            drainage_septic_issues=("flag_drainage_or_septic_issue", "sum"),
            hardware_issues=("flag_structural_hardware_issue", "sum"),
        )
        .reset_index()
        .sort_values("respondents", ascending=False)
    )
    ct_area_infra["mean_satisfaction"] = ct_area_infra["mean_satisfaction"].round(2)
    ct_area_infra.to_csv(TABLES_DIR / "eda_area_infrastructure_summary.csv", index=False)

    return {
        "numeric_summary": num_summary,
        "proportions": prop_df,
        "area_summary": ct_area_infra,
    }


def run_hypothesis_tests(df: pd.DataFrame) -> pd.DataFrame:
    """
    Execute Phase 4 hypothesis tests with assumption verification, effect sizes,
    and sample-size/power caveats.
    """
    ensure_project_dirs()
    results = []

    def _add_2x2_fisher(
        test_id: str,
        rq: str,
        objective: str,
        h0: str,
        h1: str,
        sub_df: pd.DataFrame,
        row_col: str,
        col_col: str,
        limitation: str,
    ) -> None:
        ct = pd.crosstab(sub_df[row_col], sub_df[col_col])
        if ct.shape != (2, 2):
            raise ValueError(f"{test_id} expected 2x2 table, got {ct.shape}:\n{ct}")
        arr = ct.to_numpy()
        _, _, _, expected = stats.chi2_contingency(arr, correction=False)
        min_exp = float(expected.min())
        odds_ratio, p_val = stats.fisher_exact(arr)
        v = cramers_v_2x2(arr)
        results.append(
            {
                "test_id": test_id,
                "research_question": rq,
                "statistical_test": "Fisher's Exact Test (2x2)",
                "n_analyzed": int(arr.sum()),
                "min_expected_cell_count": round(min_exp, 2),
                "why_appropriate": (
                f"Min expected cell count = {min_exp:.2f} (<5 violates Pearson Chi-square); exact test avoids asymptotic error."
                if min_exp < 5
                else f"Min expected cell count = {min_exp:.2f} (>=5); Fisher's exact test applied uniformly for exact small-sample inference."
            ),
                "objective": objective,
                "null_hypothesis": h0,
                "alt_hypothesis": h1,
                "test_statistic_name": "Odds Ratio",
                "test_statistic_value": round(float(odds_ratio), 3) if np.isfinite(odds_ratio) else "Inf",
                "p_value": round(float(p_val), 5),
                "effect_size_name": "Cramer's V (phi)",
                "effect_size_value": round(v, 3),
                "contingency_summary": str(ct.to_dict()),
                "limitation": limitation,
            }
        )

    # T1 (RQ1): Intact ESI ownership (ESI Only vs ESI+Own) vs Regular Usage
    t1_df = df[df["toilet_ownership_typology"].isin(["ESI Toilet Only", "ESI + Personal Toilet"])].copy()
    t1_df["is_dual_owner"] = t1_df["toilet_ownership_typology"] == "ESI + Personal Toilet"
    t1_df["is_regular"] = t1_df["regular_use_binary"].astype(bool)
    _add_2x2_fisher(
        "T1",
        "RQ1",
        "Test whether dual-toilet households (ESI + Personal) differ from ESI-only households in regular ESI toilet usage.",
        "H0: Regular ESI toilet usage is independent of having an alternative personal toilet.",
        "H1: Dual-toilet households have different regular ESI usage rates than ESI-only households.",
        t1_df,
        "is_dual_owner",
        "is_regular",
        "Small dual-owner subgroup (n=5); low power for modest differences.",
    )

    # T2 (RQ1): Household size vs Regular vs Non-Regular ESI usage
    t2_df = df[df["has_intact_esi_toilet"] & df["regular_use_binary"].notna()].copy()
    g_reg = t2_df.loc[t2_df["regular_use_binary"] == True, "household_size"].astype(float)
    g_non = t2_df.loc[t2_df["regular_use_binary"] == False, "household_size"].astype(float)
    u_stat, p_u = stats.mannwhitneyu(g_reg, g_non, alternative="two-sided")
    rb = rank_biserial_from_u(u_stat, len(g_reg), len(g_non))
    results.append(
        {
            "test_id": "T2",
            "research_question": "RQ1",
            "statistical_test": "Mann-Whitney U Test",
            "n_analyzed": len(t2_df),
            "min_expected_cell_count": np.nan,
            "why_appropriate": f"Non-parametric comparison of integer household size across heavily imbalanced groups (n={len(g_reg)} vs n={len(g_non)}).",
            "objective": "Compare household size between regular and non-regular ESI toilet users.",
            "null_hypothesis": "H0: Household size distributions are identical for regular and non-regular users.",
            "alt_hypothesis": "H1: Household size distributions differ between regular and non-regular users.",
            "test_statistic_name": "Mann-Whitney U",
            "test_statistic_value": round(float(u_stat), 2),
            "p_value": round(float(p_u), 5),
            "effect_size_name": "Rank-biserial r",
            "effect_size_value": round(rb, 3),
            "contingency_summary": f"Regular median={g_reg.median():.1f} (n={len(g_reg)}); Non-regular median={g_non.median():.1f} (n={len(g_non)})",
            "limitation": "Only 5 non-regular intact ESI users; severe power constraint.",
        }
    )

    # T3 (RQ2): Drainage/Septic Issue vs Regular Usage (intact ESI toilets)
    t3_df = t2_df.copy()
    t3_df["is_regular"] = t3_df["regular_use_binary"].astype(bool)
    _add_2x2_fisher(
        "T3",
        "RQ2",
        "Test association between reported drainage/septic issues and non-regular ESI toilet usage.",
        "H0: Regular ESI toilet usage is independent of reported drainage/septic issues.",
        "H1: Reported drainage/septic issues are associated with lower regular ESI toilet usage.",
        t3_df,
        "flag_drainage_or_septic_issue",
        "is_regular",
        "Cross-sectional design cannot prove causal direction; small non-use group (n=5).",
    )

    # T4 (RQ2): Toilet Condition (Good vs Fair/Poor) vs Regular Usage (intact ESI toilets)
    t4_df = t3_df[t3_df["toilet_condition_status"] == "Valid"].copy()
    t4_df["is_good_condition"] = t4_df["toilet_condition_clean"] == "Good"
    _add_2x2_fisher(
        "T4",
        "RQ2",
        "Test association between reported toilet physical condition (Good vs Fair/Poor) and regular usage.",
        "H0: Regular usage is independent of reported toilet physical condition.",
        "H1: Toilets in Fair/Poor condition have lower regular usage than Good toilets.",
        t4_df,
        "is_good_condition",
        "is_regular",
        "Self-reported condition may be influenced by respondent satisfaction or dual-toilet usage.",
    )

    # T5 (RQ3): Respondent Gender vs Maintenance Attribution (valid Female vs Household Members)
    t5_df = df[df["maintenance_role_status"] == "Valid"].copy()
    t5_df["is_female_maint"] = t5_df["maintenance_role_clean"] == "Female Household Members"
    _add_2x2_fisher(
        "T5",
        "RQ3",
        "Test whether male and female respondents attribute toilet cleaning differently (Female vs Household Members).",
        "H0: Maintenance attribution is independent of respondent gender.",
        "H1: Male and female respondents report different maintenance responsibility attributions.",
        t5_df,
        "gender",
        "is_female_maint",
        "Confounded by enumerator coding pattern across village areas (see T6).",
    )

    # T6 (Methodological Check - RQ3/RQ4): Enumerator Pattern A vs B vs Maintenance Attribution
    t6_df = t5_df[t5_df["enumerator_coding_pattern"].isin(["Pattern A ('Daily' / 5-Disease List)", "Pattern B ('Regular' / 'Not knowing')"])].copy()
    t6_df["is_pattern_a"] = t6_df["enumerator_coding_pattern"].str.startswith("Pattern A")
    _add_2x2_fisher(
        "T6",
        "RQ3 (Methodological Audit)",
        "Test whether maintenance attribution ('Female' vs 'Household') differs systematically between Enumerator Pattern A and Pattern B.",
        "H0: Recorded maintenance role does not differ by enumerator phrasing cluster.",
        "H1: Recorded maintenance role differs systematically by enumerator phrasing cluster.",
        t6_df,
        "is_pattern_a",
        "is_female_maint",
        "Demonstrates interviewer/coding-style confounding across areas (Khalavada vs other faliyas).",
    )

    # T7 (Methodological Check - RQ4): Enumerator Pattern A vs B vs Disease Reduction Reporting
    t7_df = df[df["enumerator_coding_pattern"].isin(["Pattern A ('Daily' / 5-Disease List)", "Pattern B ('Regular' / 'Not knowing')"])].copy()
    t7_df["is_pattern_a"] = t7_df["enumerator_coding_pattern"].str.startswith("Pattern A")
    t7_df["reported_5_diseases"] = t7_df["disease_reduction_clean"].str.startswith("Reported")
    _add_2x2_fisher(
        "T7",
        "RQ4 (Methodological Audit)",
        "Test whether reporting the 5-disease reduction list vs 'Not knowing' aligns with Enumerator Pattern A vs B.",
        "H0: Disease-reduction responses are independent of enumerator pattern.",
        "H1: Disease-reduction responses are strongly associated with enumerator pattern.",
        t7_df,
        "is_pattern_a",
        "reported_5_diseases",
        "Indicates enumerator-level form-entry divergence rather than purely independent household awareness.",
    )

    # T8 (RQ5): Satisfaction Score by Water Connection Type (Direct vs Manual Tank Filling)
    t8_df = df[df["water_connection_type"].isin(["Regular (No Manual-Fill Mentioned)", "Manual Tank Filling"])].copy()
    w_dir = t8_df.loc[t8_df["water_connection_type"] == "Regular (No Manual-Fill Mentioned)", "satisfaction_score"].astype(float)
    w_man = t8_df.loc[t8_df["water_connection_type"] == "Manual Tank Filling", "satisfaction_score"].astype(float)
    u_w, p_uw = stats.mannwhitneyu(w_dir, w_man, alternative="two-sided")
    rb_w = rank_biserial_from_u(u_w, len(w_dir), len(w_man))
    results.append(
        {
            "test_id": "T8",
            "research_question": "RQ5",
            "statistical_test": "Mann-Whitney U Test",
            "n_analyzed": len(t8_df),
            "min_expected_cell_count": np.nan,
            "why_appropriate": "Ordinal satisfaction score (1-5) with ceiling skewness compared across 2 water-connection groups.",
            "objective": "Compare overall satisfaction between households with direct/regular water vs manual tank-filling dependency.",
            "null_hypothesis": "H0: Satisfaction score distributions are equal across water connection modes.",
            "alt_hypothesis": "H1: Satisfaction scores differ between direct-water and manual-fill respondents.",
            "test_statistic_name": "Mann-Whitney U",
            "test_statistic_value": round(float(u_w), 2),
            "p_value": round(float(p_uw), 5),
            "effect_size_name": "Rank-biserial r",
            "effect_size_value": round(rb_w, 3),
            "contingency_summary": f"Direct mean={w_dir.mean():.2f}, med={w_dir.median():.1f} (n={len(w_dir)}); Manual-fill mean={w_man.mean():.2f}, med={w_man.median():.1f} (n={len(w_man)})",
            "limitation": "Manual tank-filling notes appeared mainly in one enumerator's cluster; non-ESI owners included.",
        }
    )

    # T9 (RQ5): Satisfaction Score by Drainage/Septic Issue Flag
    d_no = df.loc[~df["flag_drainage_or_septic_issue"], "satisfaction_score"].astype(float)
    d_yes = df.loc[df["flag_drainage_or_septic_issue"], "satisfaction_score"].astype(float)
    u_d, p_ud = stats.mannwhitneyu(d_no, d_yes, alternative="two-sided")
    rb_d = rank_biserial_from_u(u_d, len(d_no), len(d_yes))
    results.append(
        {
            "test_id": "T9",
            "research_question": "RQ5",
            "statistical_test": "Mann-Whitney U Test",
            "n_analyzed": len(df),
            "min_expected_cell_count": np.nan,
            "why_appropriate": "Ordinal satisfaction scores (1-5) compared across presence/absence of drainage/septic issues.",
            "objective": "Test whether respondents reporting drainage/septic problems report lower satisfaction.",
            "null_hypothesis": "H0: Satisfaction distributions are equal regardless of drainage/septic issue reporting.",
            "alt_hypothesis": "H1: Respondents reporting drainage/septic issues have lower satisfaction.",
            "test_statistic_name": "Mann-Whitney U",
            "test_statistic_value": round(float(u_d), 2),
            "p_value": round(float(p_ud), 5),
            "effect_size_name": "Rank-biserial r",
            "effect_size_value": round(rb_d, 3),
            "contingency_summary": f"No drainage issue mean={d_no.mean():.2f}, med={d_no.median():.1f} (n={len(d_no)}); Drainage issue mean={d_yes.mean():.2f}, med={d_yes.median():.1f} (n={len(d_yes)})",
            "limitation": "Small drainage-issue subgroup (n=9); includes 1 inconsistent rating (PND-024 scored 4 despite non-use).",
        }
    )

    # T10 (RQ5): Kruskal-Wallis of Satisfaction across Toilet Condition Categories (valid responses)
    cond_df = df[df["toilet_condition_status"] == "Valid"].copy()
    groups_cond = [
        g["satisfaction_score"].astype(float).values
        for _, g in cond_df.groupby("toilet_condition_clean")
    ]
    kw_stat, p_kw = stats.kruskal(*groups_cond)
    n_kw = len(cond_df)
    k_kw = len(groups_cond)
    eps_sq = (kw_stat - k_kw + 1) / (n_kw - k_kw) if n_kw > k_kw else float("nan")
    cond_desc = "; ".join(
        f"{name}: med={g['satisfaction_score'].median():.1f}, mean={g['satisfaction_score'].mean():.2f} (n={len(g)})"
        for name, g in cond_df.groupby("toilet_condition_clean")
    )
    results.append(
        {
            "test_id": "T10",
            "research_question": "RQ5",
            "statistical_test": "Kruskal-Wallis H Test",
            "n_analyzed": n_kw,
            "min_expected_cell_count": np.nan,
            "why_appropriate": "Non-parametric comparison of ordinal satisfaction across 3 toilet condition groups (Good, Fair, Poor).",
            "objective": "Test whether satisfaction differs across reported toilet physical condition categories.",
            "null_hypothesis": "H0: Satisfaction score distributions are identical across toilet condition categories.",
            "alt_hypothesis": "H1: At least one condition category differs in satisfaction distribution.",
            "test_statistic_name": "Kruskal-Wallis H",
            "test_statistic_value": round(float(kw_stat), 3),
            "p_value": round(float(p_kw), 5),
            "effect_size_name": "Epsilon-squared",
            "effect_size_value": round(float(eps_sq), 3),
            "contingency_summary": cond_desc,
            "limitation": "Fair group has n=1 and Poor group has n=6; unbalanced group sizes.",
        }
    )

    # T11-T13 (RQ5): Spearman Rank Correlations with Satisfaction
    for tid, col, label in [
        ("T11", "infra_issue_count", "Infrastructure Defect Count (0-4)"),
        ("T12", "age", "Respondent Age"),
        ("T13", "household_size", "Household Size"),
    ]:
        rho, p_sp = stats.spearmanr(df["satisfaction_score"].astype(float), df[col].astype(float))
        results.append(
            {
                "test_id": tid,
                "research_question": "RQ5",
                "statistical_test": "Spearman Rank Correlation",
                "n_analyzed": len(df),
                "min_expected_cell_count": np.nan,
                "why_appropriate": "Non-parametric monotonic association for ordinal/skewed survey variables without normality assumption.",
                "objective": f"Measure monotonic correlation between satisfaction score and {label}.",
                "null_hypothesis": f"H0: Spearman rho = 0 between satisfaction and {label}.",
                "alt_hypothesis": f"H1: Spearman rho != 0 between satisfaction and {label}.",
                "test_statistic_name": "Spearman rho",
                "test_statistic_value": round(float(rho), 3),
                "p_value": round(float(p_sp), 5),
                "effect_size_name": "rho^2 (shared rank variance)",
                "effect_size_value": round(float(rho ** 2), 3),
                "contingency_summary": f"n={len(df)}, rho={rho:.3f}",
                "limitation": "Observational correlation; restricted satisfaction variance (86.5% score 4 or 5).",
            }
        )

    tests_df = pd.DataFrame(results)
    tests_df.to_csv(TABLES_DIR / "statistical_hypothesis_tests.csv", index=False)
    return tests_df


def run_qualitative_coding(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Phase 5: Transparent deductive-inductive thematic coding of open-ended fields
    (`improvements_needed_raw`, `additional_comments_raw`, `non_use_reason_raw`).
    """
    ensure_project_dirs()

    themes = [
        (
            "TH1",
            "Water Supply, Tank Connection & Taps",
            r"water connection|water tank|fill.*tank|fill water|not connected|tap",
            "Households report lacking a direct main water connection (having to fill tanks manually) or requesting inside taps.",
            "Install piped water connections to toilets and fit durable internal taps.",
        ),
        (
            "TH2",
            "Terrace / Roof & Tank Leakage",
            r"lickege|lickeg|lickage|likage|linkage|leakage",
            "Multiple Khalavada households report rainwater/water leakage from the toilet roof/terrace or water tank.",
            "Conduct targeted masonry waterproofing, roof sealing, and tank-joint repair.",
        ),
        (
            "TH3",
            "Drainage & Pit / Septic Tank Issues",
            r"drainage|pit/septic|septic",
            "Drainage backflow or pit/septic issues directly halt toilet usage in multiple households.",
            "Desludge/rehabilitate soak pits, inspect drainage outlets, and clear blockages.",
        ),
        (
            "TH4",
            "Hardware, Tiles, Doors, Lighting & Ventilation",
            r"door|lock|tiles|broken|ligthing|lighting|ventilation|smell|demolished",
            "Physical deterioration (broken tiles, door/lock failures, poor ventilation/lighting, or demolition) undermines safety and dignity.",
            "Execute minor civil/carpentry retrofit package (doors, latches, tiles, vents, solar/LED bulbs).",
        ),
        (
            "TH5",
            "Western Commode & Elderly Accessibility",
            r"western|elderly can't|knee pain",
            "Elderly residents or those with knee pain request Western-style commodes or seating aids.",
            "Pilot add-on commode chairs / Western seat retrofits for households with elderly/disabled members.",
        ),
        (
            "TH6",
            "Cleaning Support & Bathing Space",
            r"cleaning support|bathroom",
            "Isolated requests for cleaning assistance and an adjacent bathing enclosure.",
            "Provide hygiene maintenance kits/orientation and assess bathing-space co-location where feasible.",
        ),
        (
            "TH7",
            "Complete Absence of Household Toilet",
            r"don't have washroom|go at night for washroom",
            "One surveyed household lacks any toilet in the house and reports walking far at night for open defecation.",
            "Prioritise immediate eligibility verification and construction support for unserved households.",
        ),
    ]

    record_rows = []
    for _, row in df.iterrows():
        imp = "" if pd.isna(row["improvements_needed_raw"]) else str(row["improvements_needed_raw"]).strip()
        com = "" if pd.isna(row["additional_comments_raw"]) else str(row["additional_comments_raw"]).strip()
        rea = "" if pd.isna(row["non_use_reason_raw"]) else str(row["non_use_reason_raw"]).strip()
        wat = "" if pd.isna(row["water_supply_raw"]) else str(row["water_supply_raw"]).strip()

        # Combine improvement requests, comments, non-use reasons, and water caveats
        # Exclude plain "Regularly" / "None" noise before matching
        combined = " | ".join([imp, com, rea, wat]).lower()
        matched_codes = []
        for code, name, pat, _, _ in themes:
            if pd.Series([combined]).str.contains(pat, regex=True).iloc[0]:
                matched_codes.append(code)

        has_substantive = len(matched_codes) > 0
        record_rows.append(
            {
                "respondent_id": row["respondent_id"],
                "area_faliya_clean": row["area_faliya_clean"],
                "improvements_needed_raw": imp,
                "additional_comments_raw": com,
                "matched_theme_codes": "; ".join(matched_codes) if matched_codes else "No Improvement Requested",
                "has_substantive_issue_text": has_substantive,
            }
        )

    coded_df = pd.DataFrame(record_rows)
    coded_df.to_csv(TABLES_DIR / "qualitative_coded_records.csv", index=False)

    substantive_n = int(coded_df["has_substantive_issue_text"].sum())
    summary_rows = []
    for code, name, _, interp, interv in themes:
        sub = coded_df[coded_df["matched_theme_codes"].str.contains(code)]
        cnt = len(sub)
        # Representative anonymised paraphrases from actual records
        sample_ids = sub["respondent_id"].head(3).tolist()
        summary_rows.append(
            {
                "theme_code": code,
                "theme_name": name,
                "respondent_count": cnt,
                "pct_of_all_52": round(cnt / len(df) * 100, 1),
                "pct_of_substantive": round(cnt / substantive_n * 100, 1) if substantive_n else 0.0,
                "substantive_denominator": substantive_n,
                "example_respondent_ids": ", ".join(sample_ids),
                "practical_interpretation": interp,
                "potential_intervention": interv,
            }
        )

    theme_summary_df = pd.DataFrame(summary_rows).sort_values("respondent_count", ascending=False)
    theme_summary_df.to_csv(TABLES_DIR / "qualitative_theme_summary.csv", index=False)
    return coded_df, theme_summary_df


def run_composite_usability_indicator(df: pd.DataFrame) -> pd.DataFrame:
    """
    Phase 8: Transparent, rule-based Infrastructure Gap Score (0-4) and
    Sanitation Usability Tiering (non-ML, defensible composite indicator).
    """
    ensure_project_dirs()
    out = df.copy()

    def _assign_tier(row: pd.Series) -> str:
        if not row["has_any_functional_toilet"]:
            return "Tier 4: No Functional Facility (Unserved / Demolished)"
        if row["regular_use_binary"] is False:
            return "Tier 3: Facility Present but Discontinued / Not Used"
        if row["infra_issue_count"] >= 2 or row["toilet_condition_clean"] != "Good":
            return "Tier 2: Active Use with Multiple / Structural Infrastructure Gaps"
        if row["infra_issue_count"] == 1:
            return "Tier 1: Active Use with Single Minor/Water Barrier"
        return "Tier 0: Active Use & No Reported Infrastructure Gaps"

    out["usability_tier"] = out.apply(_assign_tier, axis=1)
    tier_summary = (
        out.groupby("usability_tier")
        .agg(
            respondents=("respondent_id", "count"),
            mean_satisfaction=("satisfaction_score", "mean"),
            median_satisfaction=("satisfaction_score", "median"),
            mean_gap_count=("infra_issue_count", "mean"),
        )
        .reset_index()
        .sort_values("usability_tier")
    )
    tier_summary["pct_of_sample"] = (tier_summary["respondents"] / len(out) * 100).round(1)
    tier_summary["mean_satisfaction"] = tier_summary["mean_satisfaction"].round(2)
    tier_summary["mean_gap_count"] = tier_summary["mean_gap_count"].round(2)
    tier_summary.to_csv(TABLES_DIR / "advanced_usability_tiers.csv", index=False)
    return tier_summary


def run_solar_and_cross_source_analysis() -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Analyse aggregate Solar Energy PDF benchmarks (SRC-03, Bhanpur & Sankapura),
    compute Wilson CIs and village-level Fisher's exact tests, and export solar
    qualitative challenge & suggestion summaries without inventing household-level rows.
    """
    ensure_project_dirs()

    # 1. Solar proportions with 95% Wilson CIs (from verified PDF tables)
    solar_props = [
        ("Surveyed households supportive toward solar (Table 6, p.15-16)", 48, 70),
        ("Surveyed households in Bhanpur supportive (Table 6, p.15-16)", 30, 45),
        ("Surveyed households in Sankapura supportive (Table 6, p.15-16)", 18, 25),
        ("Installed households satisfied/very satisfied (Table 8, p.17)", 37, 44),
        ("Reported better reliability during outages (Table 4, p.14)", 42, 70),
        ("Reported fewer voltage fluctuations (Table 4, p.14)", 38, 70),
        ("Reported fear of installation delays (Table 10, p.19)", 12, 70),
        ("Reported Rs 50,000 upfront payment hesitation (Table 10, p.19)", 9, 70),
        ("Reported terrace space limitations (Table 9, p.18)", 6, 70),
        ("Reported panel authenticity doubts (Table 9, p.18)", 4, 70),
    ]
    sp_rows = []
    for label, k, n in solar_props:
        pct, lo, hi = wilson_ci(k, n)
        sp_rows.append(
            {
                "indicator": label,
                "count": k,
                "denominator_n": n,
                "percentage": pct,
                "wilson_95_ci_low": lo,
                "wilson_95_ci_high": hi,
            }
        )
    solar_prop_df = pd.DataFrame(sp_rows)
    solar_prop_df.to_csv(TABLES_DIR / "solar_key_proportions_wilson_ci.csv", index=False)

    # 2. Solar hypothesis tests on aggregate contingency counts from SRC-03
    solar_tests = []
    # T14: Supportive attitude (Supportive vs Neutral/Resistant) across Bhanpur (30/45) vs Sankapura (18/25)
    arr_att = np.array([[30, 15], [18, 7]])
    _, _, _, exp_att = stats.chi2_contingency(arr_att, correction=False)
    or_att, p_att = stats.fisher_exact(arr_att)
    v_att = cramers_v_2x2(arr_att)
    solar_tests.append(
        {
            "test_id": "T14",
            "initiative": "Solar (SRC-03)",
            "statistical_test": "Fisher's Exact Test (2x2)",
            "n_analyzed": 70,
            "min_expected_cell_count": round(float(exp_att.min()), 2),
            "objective": "Compare supportive solar attitude between Bhanpur (30/45) and Sankapura (18/25) respondents (Table 6, p.15-16).",
            "null_hypothesis": "H0: Supportive attitude proportion is equal across Bhanpur and Sankapura.",
            "alt_hypothesis": "H1: Supportive attitude differs between Bhanpur and Sankapura.",
            "test_statistic_name": "Odds Ratio",
            "test_statistic_value": round(float(or_att), 3),
            "p_value": round(float(p_att), 5),
            "effect_size_name": "Cramer's V (phi)",
            "effect_size_value": round(v_att, 3),
            "limitation": "Derived from aggregate report table (Table 6); no raw household covariates available.",
        }
    )

    # T15: Installation completion among interested households (Bhanpur 95/310 vs Sankapura 10/35, Table 1 p.11)
    arr_inst = np.array([[95, 215], [10, 25]])
    _, _, _, exp_inst = stats.chi2_contingency(arr_inst, correction=False)
    or_inst, p_inst = stats.fisher_exact(arr_inst)
    v_inst = cramers_v_2x2(arr_inst)
    solar_tests.append(
        {
            "test_id": "T15",
            "initiative": "Solar (SRC-03)",
            "statistical_test": "Fisher's Exact Test (2x2)",
            "n_analyzed": 345,
            "min_expected_cell_count": round(float(exp_inst.min()), 2),
            "objective": "Compare installation completion share among interested houses: Bhanpur (95/310) vs Sankapura (10/35) (Table 1, p.11).",
            "null_hypothesis": "H0: Completion rate among interested households is equal across both villages.",
            "alt_hypothesis": "H1: Completion rate differs between Bhanpur and Sankapura.",
            "test_statistic_name": "Odds Ratio",
            "test_statistic_value": round(float(or_inst), 3),
            "p_value": round(float(p_inst), 5),
            "effect_size_name": "Cramer's V (phi)",
            "effect_size_value": round(v_inst, 3),
            "limitation": "Uses report-level village counts (Table 1, p.11); ignores household wealth or terrace constraints.",
        }
    )
    solar_tests_df = pd.DataFrame(solar_tests)
    solar_tests_df.to_csv(TABLES_DIR / "solar_statistical_tests.csv", index=False)

    # 3. Solar qualitative challenges & suggestions summary (from SRC-03 Tables 9-10 & Sec 6.3, n=70)
    solar_qual_rows = [
        ("SOL-TH1", "Installation Delays & Communication Clarity", 12, 70, 17.1, "p. 16, 19 (Table 10)", "Anxiety over post-payment waiting times tied to a defective panel shipment and crew capacity; 24.3% request clearer schedule updates.", "Publish realistic queue schedules and buffer replacement stock."),
        ("SOL-TH2", "Upfront Financial Contribution (Rs 50,000)", 9, 70, 12.9, "p. 16, 19-20 (Table 10)", "Lump-sum Rs 50,000 payment strains farming budgets (Rs 1.2L-2.5L/yr); 24.3% request installment options.", "Facilitate phased payment plans or local microfinance linkage."),
        ("SOL-TH3", "Terrace Space & Custom Layout Constraints", 9, 70, 12.9, "p. 18-19 (Table 9)", "6 households report terrace space limits (older Bhanpur homes) and 3 request custom layouts around water tanks/antennas.", "Conduct pre-installation terrace engineering surveys with custom racking."),
        ("SOL-TH4", "Panel & Net-Meter Authenticity Trust", 7, 70, 10.0, "p. 16, 18 (Table 9)", "4 households (mainly Sankapura) doubt Adani panel authenticity and 3 suspect refurbished meters; 21.4% request written certificates.", "Issue Adani serial-number authenticity certificates and sealed meter proofs at handover."),
        ("SOL-TH5", "Political Distrust & Subsidy Misinformation", 9, 70, 12.9, "p. 19-20 (Table 10)", "5 households resist due to political framing and 4 cite rumors of free/double subsidies.", "Distribute transparent printed subsidy breakdown flyers via neutral village meetings."),
        ("SOL-TH6", "After-Sales Maintenance & Helpline Awareness", 11, 70, 15.7, "p. 16, 22 (Sec 6.3, 8.2-8.3)", "15.7% request technical support; 32% request panel-cleaning/troubleshooting training; only 34% know the toll-free helpline (service center 45 km in Mehsana).", "Train local village solar technicians and distribute laminated helpline/maintenance cards."),
    ]
    solar_qual_df = pd.DataFrame(
        solar_qual_rows,
        columns=[
            "theme_code",
            "theme_name",
            "households_cited",
            "denominator_n",
            "pct_of_surveyed",
            "pdf_page_ref",
            "evidence_summary",
            "potential_intervention",
        ],
    )
    solar_qual_df.to_csv(TABLES_DIR / "qualitative_solar_themes.csv", index=False)
    return solar_prop_df, solar_tests_df, solar_qual_df


def run_all_stage4() -> None:
    """Execute complete analytical pipeline across Sanitation and Solar initiatives."""
    build_source_inventory()
    build_pdf_extracted_datasets()
    df_clean = load_cleaned_survey()
    df_raw = load_raw_survey(preserve_strings=True)

    eda = compute_descriptive_summaries(df_clean)
    tests_df = run_hypothesis_tests(df_clean)
    _, theme_df = run_qualitative_coding(df_clean)
    tier_df = run_composite_usability_indicator(df_clean)
    solar_prop_df, solar_tests_df, solar_qual_df = run_solar_and_cross_source_analysis()

    # Generate all 11 figures
    figs = [
        plot_data_quality_overview(df_clean, df_raw),
        plot_demographics_and_geography(df_clean),
        plot_ownership_and_usage(df_clean),
        plot_infrastructure_barriers(df_clean),
        plot_gender_maintenance_and_enumerator(df_clean),
        plot_community_perceptions(df_clean),
        plot_satisfaction_analysis(df_clean),
        plot_qualitative_themes(theme_df),
        plot_solar_adoption_and_satisfaction(),
        plot_solar_barriers_and_financials(),
        plot_sanitation_report_vs_primary(df_clean),
    ]

    print("=== COMPLETE ANALYTICAL PIPELINE EXECUTED ===")
    print("Sanitation Numeric Summary:")
    print(eda["numeric_summary"].to_string(index=False))
    print("\nSanitation Statistical Tests (T1-T13):", len(tests_df))
    print("Solar Statistical Tests (T14-T15):")
    print(solar_tests_df[["test_id", "statistical_test", "n_analyzed", "test_statistic_value", "p_value", "effect_size_value"]].to_string(index=False))
    print("\nSolar Proportions (Wilson 95% CI):")
    print(solar_prop_df.to_string(index=False))
    print("\nGenerated Figures:", len(figs))
    for f in figs:
        print(" ", f.name)


if __name__ == "__main__":
    run_all_stage4()
