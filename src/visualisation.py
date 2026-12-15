"""
Stage 4: Publication-Grade Visualisation Module for GramInsight Rural Sanitation Analytics.

Generates purposeful, cleanly annotated figures in `outputs/figures/` with explicit
denominators and source notes. Every chart maps directly to an analytical question.
"""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np

from data_loader import FIGURES_DIR, ensure_project_dirs


# Colorblind-safe, consistent palette
PALETTE = {
    "primary": "#1B4F72",
    "secondary": "#2E86AB",
    "accent": "#E67E22",
    "danger": "#C0392B",
    "success": "#239B56",
    "muted": "#7F8C8D",
    "light_bg": "#F8F9FA",
}


def _configure_style() -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "axes.edgecolor": "#CCCCCC",
            "axes.titleweight": "bold",
            "axes.titlesize": 12,
            "axes.labelsize": 10,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
            "font.family": "DejaVu Sans",
        }
    )


def plot_data_quality_overview(df_clean: pd.DataFrame, df_raw: pd.DataFrame) -> Path:
    """Figure 1: Missingness in raw columns and Valid/Ambiguous/N-A status across key clean fields."""
    _configure_style()
    ensure_project_dirs()

    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))

    # Left: Raw missingness for columns with >0 missing + summary of complete columns
    raw_miss = (df_raw.astype(str).apply(lambda s: s.str.strip() == "").sum() / len(df_raw) * 100)
    miss_non_zero = raw_miss[raw_miss > 0].sort_values(ascending=True)
    ax0 = axes[0]
    short_labels = [
        "Additional comments\n(optional text)",
        "ASHA: Disease reduction",
        "ASHA: % reduction est.",
        "ASHA: Maintenance check",
        "ASHA: Promotion challenges",
    ]
    bars = ax0.barh(short_labels, miss_non_zero.values, color=[PALETTE["accent"]] + [PALETTE["muted"]] * 4)
    ax0.set_xlim(0, 115)
    ax0.set_xlabel("Missing Values (% of n = 52)")
    ax0.set_title("A. Raw Missingness (26/31 Columns Have 0% Blank)")
    for b in bars:
        w = b.get_width()
        ax0.text(w + 1.5, b.get_y() + b.get_height() / 2, f"{w:.1f}%", va="center", fontsize=9)

    # Right: Validity status breakdown in cleaned analytical columns
    status_fields = [
        ("usage_frequency_status", "Usage Frequency"),
        ("water_supply_status", "Water Supply"),
        ("toilet_condition_status", "Toilet Condition"),
        ("accessibility_status", "Accessibility"),
        ("maintenance_role_status", "Maintenance Role"),
        ("women_safety_status", "Women's Safety"),
        ("disease_reduction_status", "Disease Reduction"),
    ]
    rows = []
    for col, label in status_fields:
        vc = df_clean[col].value_counts()
        valid_c = vc.get("Valid", 0) + vc.get("Valid (Mapped from Reason)", 0) + vc.get("Valid (Caveated)", 0) + vc.get("Valid (Unaware)", 0)
        na_c = vc.get("Not Applicable", 0)
        amb_c = vc.get("Ambiguous", 0) + vc.get("Inconsistent / Dual-Toilet", 0)
        rows.append({"Field": label, "Valid": valid_c, "Not Applicable": na_c, "Ambiguous / Inconsistent": amb_c})
    stat_df = pd.DataFrame(rows).set_index("Field")

    ax1 = axes[1]
    stat_df.plot(
        kind="barh",
        stacked=True,
        ax=ax1,
        color=[PALETTE["success"], PALETTE["muted"], PALETTE["danger"]],
    )
    ax1.set_xlim(0, 56)
    ax1.set_xlabel("Number of Respondents (n = 52)")
    ax1.set_ylabel("")
    ax1.set_title("B. Response Validity Separation After Cleaning")
    ax1.legend(loc="lower right", frameon=True, fontsize=8)

    fig.suptitle(
        "Punadra Sanitation Survey: Data Completeness and Validity Audit (n = 52)",
        fontsize=13,
        fontweight="bold",
        y=1.02,
    )
    fig.tight_layout()
    out = FIGURES_DIR / "fig01_missingness_and_data_quality.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_demographics_and_geography(df: pd.DataFrame) -> Path:
    """Figure 2: Respondent Age, Household Size, and Area/Faliya distribution."""
    _configure_style()
    ensure_project_dirs()

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.8))

    # Age histogram
    ax0 = axes[0]
    sns.histplot(df["age"], bins=10, kde=False, color=PALETTE["secondary"], edgecolor="white", ax=ax0)
    ax0.axvline(df["age"].median(), color=PALETTE["danger"], linestyle="--", linewidth=1.8, label=f"Median: {df['age'].median():.0f} yrs")
    ax0.set_title("A. Respondent Age Distribution")
    ax0.set_xlabel("Age (Years)")
    ax0.set_ylabel("Respondents (n = 52)")
    ax0.legend(fontsize=8)

    # Household size bar/hist
    ax1 = axes[1]
    hh_vc = df["household_size"].value_counts().sort_index()
    ax1.bar(hh_vc.index.astype(str), hh_vc.values, color=PALETTE["primary"])
    ax1.set_title(f"B. Household Size (Median = {df['household_size'].median():.0f})")
    ax1.set_xlabel("People in Household")
    ax1.set_ylabel("Respondents (n = 52)")
    for x, y in enumerate(hh_vc.values):
        ax1.text(x, y + 0.25, str(y), ha="center", fontsize=8)

    # Area/Faliya horizontal bar
    ax2 = axes[2]
    area_vc = df["area_faliya_clean"].value_counts().sort_values(ascending=True)
    bars = ax2.barh(area_vc.index, area_vc.values, color=PALETTE["accent"])
    ax2.set_xlim(0, area_vc.max() + 4)
    ax2.set_title("C. Respondents by Area / Faliya")
    ax2.set_xlabel("Respondents (n = 52)")
    for b in bars:
        w = b.get_width()
        ax2.text(w + 0.4, b.get_y() + b.get_height() / 2, f"{int(w)} ({w/len(df)*100:.1f}%)", va="center", fontsize=8)

    fig.suptitle(
        "Respondent Demographics and Geographic Coverage — Punadra, Gujarat (n = 52)",
        fontsize=13,
        fontweight="bold",
        y=1.02,
    )
    fig.tight_layout()
    out = FIGURES_DIR / "fig02_sample_demographics_and_areas.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_ownership_and_usage(df: pd.DataFrame) -> Path:
    """Figure 3: Ownership Typology and Regular vs Non-Use Breakdown."""
    _configure_style()
    ensure_project_dirs()

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.0))

    # Left: Ownership typology
    ax0 = axes[0]
    own_vc = df["toilet_ownership_typology"].value_counts().sort_values(ascending=True)
    colors_own = [
        PALETTE["danger"] if ("No Toilet" in idx or "Demolished" in idx) else
        PALETTE["accent"] if "Personal" in idx else
        PALETTE["secondary"] if "+" in idx else PALETTE["primary"]
        for idx in own_vc.index
    ]
    bars = ax0.barh(own_vc.index, own_vc.values, color=colors_own)
    ax0.set_xlim(0, own_vc.max() + 8)
    ax0.set_title("A. Toilet Access & Ownership Typology (n = 52)")
    ax0.set_xlabel("Respondents")
    for b in bars:
        w = b.get_width()
        ax0.text(w + 0.6, b.get_y() + b.get_height() / 2, f"{int(w)} ({w/len(df)*100:.1f}%)", va="center", fontsize=9)

    # Right: Usage frequency among ESI-assigned cohort (n = 45) vs full sample
    ax1 = axes[1]
    esi_df = df[df["esi_toilet_access_clean"].str.startswith("Yes")]
    use_vc = esi_df["usage_frequency_clean"].value_counts().sort_values(ascending=True)
    colors_use = [
        PALETTE["success"] if idx in {"Daily", "Regular"} else
        PALETTE["muted"] if "Not Applicable" in idx else PALETTE["danger"]
        for idx in use_vc.index
    ]
    bars2 = ax1.barh(use_vc.index, use_vc.values, color=colors_use)
    ax1.set_xlim(0, use_vc.max() + 6)
    ax1.set_title(f"B. Usage of ESI Washroom Among ESI Recipients (n = {len(esi_df)})")
    ax1.set_xlabel("Respondents")
    for b in bars2:
        w = b.get_width()
        ax1.text(w + 0.5, b.get_y() + b.get_height() / 2, f"{int(w)} ({w/len(esi_df)*100:.1f}%)", va="center", fontsize=9)

    fig.suptitle(
        "RQ1: From Facility Access to Actual Sustained Usage",
        fontsize=13,
        fontweight="bold",
        y=1.02,
    )
    fig.tight_layout()
    out = FIGURES_DIR / "fig03_ownership_vs_usage.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_infrastructure_barriers(df: pd.DataFrame) -> Path:
    """Figure 4: Infrastructure Defect Flags and Water Connection Mode."""
    _configure_style()
    ensure_project_dirs()

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.0))

    # Left: Reported defect flags across all respondents (n = 52)
    ax0 = axes[0]
    flag_map = {
        "flag_water_tank_manual_or_needed": "Water Supply / Manual Tank-Fill / Taps",
        "flag_leakage_issue": "Terrace / Water Tank Leakage",
        "flag_drainage_or_septic_issue": "Drainage / Pit / Septic Tank Issue",
        "flag_structural_hardware_issue": "Hardware / Tiles / Door / Broken / Demolished",
        "flag_western_toilet_needed": "Western Commode Requested",
    }
    counts = pd.Series({label: int(df[col].sum()) for col, label in flag_map.items()}).sort_values(ascending=True)
    bars = ax0.barh(counts.index, counts.values, color=PALETTE["secondary"])
    ax0.set_xlim(0, counts.max() + 8)
    ax0.set_title("A. Infrastructure Gaps & Requests Mentioned (n = 52)")
    ax0.set_xlabel("Number of Respondents Mentioning Issue")
    for b in bars:
        w = b.get_width()
        ax0.text(w + 0.5, b.get_y() + b.get_height() / 2, f"{int(w)} ({w/len(df)*100:.1f}%)", va="center", fontsize=9)

    # Right: Water connection mode among functional toilet respondents
    ax1 = axes[1]
    wc_vc = df["water_connection_type"].value_counts().sort_values(ascending=True)
    colors_wc = [
        PALETTE["accent"] if "Manual" in idx else
        PALETTE["success"] if "Regular" in idx else PALETTE["muted"]
        for idx in wc_vc.index
    ]
    bars2 = ax1.barh(wc_vc.index, wc_vc.values, color=colors_wc)
    ax1.set_xlim(0, wc_vc.max() + 8)
    ax1.set_title("B. Reported Water Supply Mode (n = 52)")
    ax1.set_xlabel("Respondents")
    for b in bars2:
        w = b.get_width()
        ax1.text(w + 0.6, b.get_y() + b.get_height() / 2, f"{int(w)} ({w/len(df)*100:.1f}%)", va="center", fontsize=9)

    fig.suptitle(
        "RQ2: Physical Infrastructure Barriers and Water Connection Dependency",
        fontsize=13,
        fontweight="bold",
        y=1.02,
    )
    fig.tight_layout()
    out = FIGURES_DIR / "fig04_infrastructure_barriers.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_gender_maintenance_and_enumerator(df: pd.DataFrame) -> Path:
    """Figure 5: Maintenance Responsibility by Respondent Gender and Enumerator Pattern."""
    _configure_style()
    ensure_project_dirs()

    valid_m = df[df["maintenance_role_status"] != "Not Applicable"].copy()
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.0))

    # Left: Maintenance by Respondent Gender
    ct1 = pd.crosstab(valid_m["gender"], valid_m["maintenance_role_clean"])
    ct1.plot(
        kind="bar",
        stacked=True,
        ax=axes[0],
        color=[PALETTE["danger"], PALETTE["accent"], PALETTE["secondary"]],
    )
    axes[0].set_title(f"A. Maintenance Attribution by Respondent Gender (n = {len(valid_m)})")
    axes[0].set_xlabel("Respondent Gender")
    axes[0].set_ylabel("Count")
    axes[0].tick_params(axis="x", rotation=0)
    axes[0].legend(title="Reported Cleaner", fontsize=8, loc="upper right")

    # Right: Maintenance by Enumerator Coding Pattern
    ct2 = pd.crosstab(valid_m["enumerator_coding_pattern"], valid_m["maintenance_role_clean"])
    ct2.plot(
        kind="bar",
        stacked=True,
        ax=axes[1],
        color=[PALETTE["danger"], PALETTE["accent"], PALETTE["secondary"]],
    )
    axes[1].set_title(f"B. Maintenance Attribution by Enumerator Pattern (n = {len(valid_m)})")
    axes[1].set_xlabel("Enumerator Coding Pattern")
    axes[1].set_ylabel("Count")
    axes[1].tick_params(axis="x", rotation=12)
    axes[1].legend(title="Reported Cleaner", fontsize=8, loc="upper right")

    fig.suptitle(
        "RQ3: Gendered Maintenance Attribution vs. Enumerator Phrasing Effects",
        fontsize=13,
        fontweight="bold",
        y=1.02,
    )
    fig.tight_layout()
    out = FIGURES_DIR / "fig05_gender_maintenance_and_enumerator.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_community_perceptions(df: pd.DataFrame) -> Path:
    """Figure 6: Self-Reported Community/Health Perceptions + Enumerator Sensitivity Check."""
    _configure_style()
    ensure_project_dirs()

    fig, axes = plt.subplots(1, 2, figsize=(14, 5.2))

    # Left: Proportions reporting positive perceptions among applicable/valid
    metrics = [
        ("Women & girls feel safer", (df["women_safety_clean"] == "Yes").sum(), (df["women_safety_status"] != "Not Applicable").sum()),
        ("Encourage neighbours", (df["encourage_neighbours_clean"] == "Yes").sum(), (df["encourage_neighbours_status"] != "Not Applicable").sum()),
        ("Cleanliness improved (incl. caveated)", df["cleanliness_improved_clean"].str.startswith("Yes").sum(), (df["cleanliness_improved_status"] != "Not Applicable").sum()),
        ("Open defecation reduced/stopped", (df["open_defecation_reduced_clean"] == "Yes").sum(), (df["open_defecation_reduced_status"] != "Not Applicable").sum()),
        ("Children fall sick less often", (df["children_less_sick_clean"] == "Yes").sum(), (df["children_less_sick_status"] != "Not Applicable").sum()),
        ("Pregnant/elderly difficulties reduced", df["pregnant_elderly_reduced_diff_clean"].str.startswith("Yes").sum(), (df["pregnant_elderly_reduced_diff_status"] != "Not Applicable").sum()),
        ("5-disease list reduction reported", df["disease_reduction_clean"].str.startswith("Reported").sum(), (df["disease_reduction_status"] != "Not Applicable").sum()),
    ]
    mdf = pd.DataFrame(metrics, columns=["Indicator", "YesCount", "ApplicableN"])
    mdf["Pct"] = mdf["YesCount"] / mdf["ApplicableN"] * 100
    mdf = mdf.sort_values("Pct", ascending=True)

    ax0 = axes[0]
    bars = ax0.barh(mdf["Indicator"], mdf["Pct"], color=PALETTE["primary"])
    ax0.set_xlim(0, 115)
    ax0.set_xlabel("% of Applicable Respondents (Self-Reported)")
    ax0.set_title("A. Self-Reported Sanitation & Health Perceptions")
    for b, (_, row) in zip(bars, mdf.iterrows()):
        w = b.get_width()
        ax0.text(w + 1.5, b.get_y() + b.get_height() / 2, f"{w:.1f}% ({int(row['YesCount'])}/{int(row['ApplicableN'])})", va="center", fontsize=8)

    # Right: Disease reduction vs Enumerator coding pattern
    ax1 = axes[1]
    ct_dis = pd.crosstab(df["enumerator_coding_pattern"], df["disease_reduction_clean"])
    ct_dis.plot(
        kind="bar",
        stacked=True,
        ax=ax1,
        color=[PALETTE["muted"], PALETTE["success"], PALETTE["secondary"]],
    )
    ax1.set_title("B. Disease Reduction Answers by Enumerator Pattern")
    ax1.set_xlabel("Enumerator Coding Pattern")
    ax1.set_ylabel("Respondents (n = 52)")
    ax1.tick_params(axis="x", rotation=12)
    ax1.legend(title="Response", fontsize=8)

    fig.suptitle(
        "RQ4: Self-Reported Perceptions and Interviewer Uniformity Check",
        fontsize=13,
        fontweight="bold",
        y=1.02,
    )
    fig.tight_layout()
    out = FIGURES_DIR / "fig06_community_perceptions_and_enumerator_check.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_satisfaction_analysis(df: pd.DataFrame) -> Path:
    """Figure 7: Overall Satisfaction Distribution & Stratification by Condition / Defect Count."""
    _configure_style()
    ensure_project_dirs()

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 4.8))

    # Left: Overall satisfaction counts
    ax0 = axes[0]
    sat_vc = df["satisfaction_score"].value_counts().reindex([1, 2, 3, 4, 5], fill_value=0)
    colors_sat = [PALETTE["danger"], PALETTE["danger"], PALETTE["accent"], PALETTE["secondary"], PALETTE["success"]]
    bars = ax0.bar(sat_vc.index.astype(str), sat_vc.values, color=colors_sat)
    ax0.set_ylim(0, sat_vc.max() + 5)
    ax0.set_title(f"A. Overall Satisfaction Score Distribution (n = 52, Median = {df['satisfaction_score'].median():.0f})")
    ax0.set_xlabel("Satisfaction Score (1 = Lowest, 5 = Highest)")
    ax0.set_ylabel("Respondents")
    for x, y in enumerate(sat_vc.values):
        ax0.text(x, y + 0.5, f"{y}\n({y/len(df)*100:.1f}%)", ha="center", fontsize=8)

    # Right: Satisfaction by number of reported infrastructure defects
    ax1 = axes[1]
    sns.boxplot(
        data=df,
        x="infra_issue_count",
        y="satisfaction_score",
        color=PALETTE["secondary"],
        ax=ax1,
        width=0.5,
    )
    sns.stripplot(
        data=df,
        x="infra_issue_count",
        y="satisfaction_score",
        color=PALETTE["primary"],
        alpha=0.65,
        jitter=0.18,
        ax=ax1,
    )
    ax1.set_ylim(0.5, 5.5)
    ax1.set_title("B. Satisfaction vs. Infrastructure Defect Count (0–4)")
    ax1.set_xlabel("Number of Distinct Infrastructure Defect Domains Reported")
    ax1.set_ylabel("Satisfaction Score (1–5)")

    fig.suptitle(
        "RQ5: Satisfaction Patterns and Infrastructure Defect Sensitivity",
        fontsize=13,
        fontweight="bold",
        y=1.02,
    )
    fig.tight_layout()
    out = FIGURES_DIR / "fig07_satisfaction_by_condition_and_issues.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_qualitative_themes(theme_summary_df: pd.DataFrame) -> Path:
    """Figure 8: Qualitative Improvement & Comment Themes."""
    _configure_style()
    ensure_project_dirs()

    df_plot = theme_summary_df.sort_values("respondent_count", ascending=True)
    fig, ax = plt.subplots(figsize=(10, 5.0))
    bars = ax.barh(df_plot["theme_name"], df_plot["respondent_count"], color=PALETTE["primary"])
    ax.set_xlim(0, df_plot["respondent_count"].max() + 6)
    ax.set_xlabel("Number of Respondents Mentioning Theme")
    ax.set_title("RQ6: Qualitative Thematic Breakdown of Requested Improvements & Comments (n = 52)")
    for b, (_, r) in zip(bars, df_plot.iterrows()):
        w = b.get_width()
        ax.text(
            w + 0.4,
            b.get_y() + b.get_height() / 2,
            f"{int(w)} ({r['pct_of_all_52']:.1f}% of all; {r['pct_of_substantive']:.1f}% of substantive)",
            va="center",
            fontsize=8.5,
        )
    fig.tight_layout()
    out = FIGURES_DIR / "fig08_qualitative_improvement_themes.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_solar_adoption_and_satisfaction() -> Path:
    """
    Figure 9: Solar Energy Adoption Pipeline, Community Attitude (n=70),
    and Installed Household Satisfaction (n=44) from Solar Impact Report (SRC-03).
    """
    _configure_style()
    ensure_project_dirs()

    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.8))

    # A. Village Installation Pipeline (Table 1, p. 11)
    ax0 = axes[0]
    cats = ["Installed", "Awaiting", "Declined"]
    bhanpur = [95, 180, 25]
    sankapura = [10, 20, 5]
    x = np.arange(len(cats))
    w = 0.35
    b1 = ax0.bar(x - w / 2, bhanpur, width=w, label="Bhanpur (335 houses)", color=PALETTE["primary"])
    b2 = ax0.bar(x + w / 2, sankapura, width=w, label="Sankapura (40 active / 108 total)", color=PALETTE["accent"])
    ax0.set_xticks(x)
    ax0.set_xticklabels(cats)
    ax0.set_ylim(0, 210)
    ax0.set_ylabel("Households")
    ax0.set_title("A. Solar Installation Pipeline (Table 1, p. 11)")
    ax0.legend(fontsize=8)
    for bar_group in (b1, b2):
        for b in bar_group:
            h = b.get_height()
            ax0.text(b.get_x() + b.get_width() / 2, h + 3, str(int(h)), ha="center", fontsize=8)

    # B. Community Attitude (Table 6, p. 15-16, n=70)
    ax1 = axes[1]
    att_cats = ["Supportive", "Neutral", "Resistant"]
    att_b = [30, 10, 5]
    att_s = [18, 5, 2]
    ax1.bar(att_cats, att_b, label="Bhanpur (n=45)", color=PALETTE["secondary"])
    ax1.bar(att_cats, att_s, bottom=att_b, label="Sankapura (n=25)", color=PALETTE["success"])
    ax1.set_ylim(0, 58)
    ax1.set_ylabel("Surveyed Households (n = 70)")
    ax1.set_title("B. Community Attitude (Table 6, p. 15-16)")
    ax1.legend(fontsize=8)
    for i, (vb, vs) in enumerate(zip(att_b, att_s)):
        tot = vb + vs
        ax1.text(i, tot + 1.2, f"{tot} ({tot/70*100:.1f}%)", ha="center", fontsize=8.5)

    # C. Satisfaction Among Installed Households (Table 8, p. 17, n=44)
    ax2 = axes[2]
    sat_scores = ["2\n(Dissatisfied)", "3\n(Neutral)", "4\n(Satisfied)", "5\n(Very Satisfied)"]
    sat_counts = [2, 5, 14, 23]
    colors = [PALETTE["danger"], PALETTE["accent"], PALETTE["secondary"], PALETTE["success"]]
    bars = ax2.bar(sat_scores, sat_counts, color=colors)
    ax2.set_ylim(0, 28)
    ax2.set_ylabel("Installed Respondents (n = 44)")
    ax2.set_title("C. Solar Satisfaction (Mean 4.32/5, Table 8 p. 17)")
    for b, cnt in zip(bars, sat_counts):
        ax2.text(b.get_x() + b.get_width() / 2, cnt + 0.6, f"{cnt}\n({cnt/44*100:.1f}%)", ha="center", fontsize=8)

    fig.suptitle(
        "ESI Sughad Solar Initiative (Bhanpur & Sankapura): Adoption & Perceptions (SRC-03 Aggregate Data)",
        fontsize=12.5,
        fontweight="bold",
        y=1.02,
    )
    fig.tight_layout()
    out = FIGURES_DIR / "fig09_solar_adoption_and_satisfaction.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_solar_barriers_and_financials() -> Path:
    """
    Figure 10: Solar Technical & Financial/Trust Barriers (n=70, Tables 9-10)
    and Projected Monthly Electricity Bills Before vs. After Solar (Table B3).
    """
    _configure_style()
    ensure_project_dirs()

    fig, axes = plt.subplots(1, 2, figsize=(14, 5.0))

    # A. Technical & Financial Barriers (Tables 9 & 10, p. 18-19, n=70)
    ax0 = axes[0]
    issues = [
        "Fear of installation delays (Fin/Trust)",
        "Rs 50,000 upfront hesitation (Fin/Trust)",
        "Terrace space limitations (Technical)",
        "Political distrust (Fin/Trust)",
        "Panel authenticity doubts (Technical)",
        "Duplicate benefit rumors (Fin/Trust)",
        "Meter quality concerns (Technical)",
        "Custom layout requests (Technical)",
        "Wiring/connection issues (Technical)",
    ]
    counts = [12, 9, 6, 5, 4, 4, 3, 3, 2]
    colors = [PALETTE["accent"] if "Fin/Trust" in s else PALETTE["secondary"] for s in issues]
    y_pos = np.arange(len(issues))
    bars = ax0.barh(y_pos, counts[::-1], color=colors[::-1])
    ax0.set_yticks(y_pos)
    ax0.set_yticklabels(issues[::-1], fontsize=8.5)
    ax0.set_xlim(0, 15.5)
    ax0.set_xlabel("Households Reporting Barrier (n = 70 surveyed)")
    ax0.set_title("A. Solar Technical & Financial/Trust Challenges (p. 18-19)")
    for b in bars:
        w = b.get_width()
        ax0.text(w + 0.3, b.get_y() + b.get_height() / 2, f"{int(w)} ({w/70*100:.1f}%)", va="center", fontsize=8)

    # B. Projected Monthly Bill Midpoints Before vs After Solar (Table B3, p. 26-27)
    ax1 = axes[1]
    tiers = ["Small\n(1-3 members)", "Medium\n(4-6 members)", "Large\n(7+ members)", "Report Average"]
    before_mid = [700, 1050, 1350, 1000]
    after_mid = [350, 525, 675, 500]
    x = np.arange(len(tiers))
    w = 0.35
    b_bef = ax1.bar(x - w / 2, before_mid, width=w, label="Before Solar (INR/mo)", color=PALETTE["muted"])
    b_aft = ax1.bar(x + w / 2, after_mid, width=w, label="Projected After Solar (INR/mo)", color=PALETTE["success"])
    ax1.set_xticks(x)
    ax1.set_xticklabels(tiers, fontsize=9)
    ax1.set_ylim(0, 1600)
    ax1.set_ylabel("Monthly Electricity Expenditure (INR, Midpoint)")
    ax1.set_title("B. Projected Bill Reduction by Household Size (Table B3, p. 26-27)")
    ax1.legend(fontsize=8.5)
    for bar_group in (b_bef, b_aft):
        for b in bar_group:
            h = b.get_height()
            ax1.text(b.get_x() + b.get_width() / 2, h + 25, f"Rs {int(h)}", ha="center", fontsize=8)

    fig.suptitle(
        "Solar Energy Initiative: Implementation Challenges & Projected Financial Relief (SRC-03)",
        fontsize=12.5,
        fontweight="bold",
        y=1.02,
    )
    fig.tight_layout()
    out = FIGURES_DIR / "fig10_solar_barriers_and_financials.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_sanitation_report_vs_primary(df_clean: pd.DataFrame) -> Path:
    """
    Figure 11: Transparent Source Comparison Between Primary Sanitation Survey (SRC-01, n=52)
    and Sanitation Impact Assessment PDF (SRC-02, n=150 extrapolated to 505).
    """
    _configure_style()
    ensure_project_dirs()

    esi_intact = df_clean[df_clean["has_intact_esi_toilet"] == True]
    valid_water = df_clean[df_clean["water_supply_status"] == "Valid"]
    valid_safety = df_clean[df_clean["women_safety_status"] != "Not Applicable"]

    metrics = [
        "ESI/TTEC Toilet Access",
        "Regular Toilet Usage",
        "Women/Girls Feel Safer",
        "Manual Water Tank Filling",
        "Drainage / Septic Issue",
        "Water / Terrace Leakage",
        "Satisfaction >= 4 / 5",
    ]
    src01_pct = [
        round(df_clean["esi_toilet_access_clean"].str.startswith("Yes").sum() / len(df_clean) * 100, 1),
        round((esi_intact["regular_use_binary"] == True).sum() / len(esi_intact) * 100, 1),
        round((valid_safety["women_safety_clean"] == "Yes").sum() / len(valid_safety) * 100, 1),
        round((valid_water["water_connection_type"] == "Manual Tank Filling").sum() / len(valid_water) * 100, 1),
        round(df_clean["flag_drainage_or_septic_issue"].sum() / len(df_clean) * 100, 1),
        round(df_clean["flag_leakage_issue"].sum() / len(df_clean) * 100, 1),
        round((df_clean["satisfaction_score"] >= 4).sum() / len(df_clean) * 100, 1),
    ]
    # Exact percentages reported in SRC-02 (Pages 6, 7, 8, 11)
    src02_pct = [94.7, 92.1, 90.1, 40.0, 15.4, 12.1, 84.1]

    y = np.arange(len(metrics))
    h = 0.36
    fig, ax = plt.subplots(figsize=(11.5, 5.5))
    b1 = ax.barh(y + h / 2, src01_pct, height=h, label="Primary Survey (SRC-01, n=52, Dec 3)", color=PALETTE["primary"])
    b2 = ax.barh(y - h / 2, src02_pct, height=h, label="Impact PDF Report (SRC-02, n=150 -> 505)", color=PALETTE["accent"])
    ax.set_yticks(y)
    ax.set_yticklabels(metrics, fontsize=9.5)
    ax.set_xlim(0, 112)
    ax.set_xlabel("Reported Percentage (%)")
    ax.set_title("Cross-Source Reconciliation Check: Primary Survey (SRC-01) vs. Sanitation PDF (SRC-02)")
    ax.legend(loc="lower right", fontsize=9)
    for bar_group in (b1, b2):
        for b in bar_group:
            w = b.get_width()
            ax.text(w + 1.2, b.get_y() + b.get_height() / 2, f"{w:.1f}%", va="center", fontsize=8)

    fig.tight_layout()
    out = FIGURES_DIR / "fig11_sanitation_report_vs_primary_survey.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out
