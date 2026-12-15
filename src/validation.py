"""
Stage 3: Automated Data Quality & Validation Checks for `cleaned_data.csv`.

Verifies row-count preservation, absence of PII, numeric domain constraints,
valid/ambiguous/not-applicable status breakdowns, and writes `reports/data_quality_report.md`.
"""

from pathlib import Path
from typing import Dict, List
import pandas as pd

from data_loader import PROJECT_ROOT, PROCESSED_DIR, load_cleaned_survey, load_raw_survey


def validate_cleaned_dataset(
    df_clean: pd.DataFrame | None = None,
    df_raw: pd.DataFrame | None = None,
) -> Dict[str, object]:
    """Run assertion-backed validation checks on the cleaned dataset."""
    if df_clean is None:
        df_clean = load_cleaned_survey()
    if df_raw is None:
        df_raw = load_raw_survey(preserve_strings=True)

    checks: List[dict] = []

    # 1. Record count preservation
    row_match = len(df_clean) == len(df_raw) == 52
    checks.append(
        {
            "check": "Record Count Preservation",
            "passed": row_match,
            "details": f"Cleaned={len(df_clean)}, Raw={len(df_raw)} (expected 52)",
        }
    )

    # 2. Zero PII leakage
    forbidden_cols = {"Name of respondent", "Name of respondent ", "respondent_name_pii", "Timestamp", "timestamp_raw"}
    leaked_cols = forbidden_cols.intersection(set(df_clean.columns))
    # Also ensure no raw respondent names appear anywhere in cleaned string columns
    raw_names = [n.strip() for n in df_raw["Name of respondent "].tolist() if n.strip()]
    text_blob = df_clean.astype(object).fillna("").astype(str).agg(" ".join, axis=1).str.lower().str.cat(sep=" ")
    # Check multi-token full names (length >= 8) to avoid false matches on common short words
    leaked_names = [n for n in raw_names if len(n) >= 8 and n.lower() in text_blob]
    pii_ok = (len(leaked_cols) == 0) and (len(leaked_names) == 0)
    checks.append(
        {
            "check": "PII Removal Verification",
            "passed": pii_ok,
            "details": f"Forbidden columns={list(leaked_cols)}, leaked full names={leaked_names}",
        }
    )

    # 3. Numeric range validation
    age_ok = bool(df_clean["age"].between(18, 100).all() and df_clean["age"].notna().all())
    hh_ok = bool(df_clean["household_size"].between(1, 25).all() and df_clean["household_size"].notna().all())
    sat_ok = bool(df_clean["satisfaction_score"].between(1, 5).all() and df_clean["satisfaction_score"].notna().all())
    checks.append(
        {
            "check": "Numeric Domain Bounds",
            "passed": age_ok and hh_ok and sat_ok,
            "details": (
                f"Age [{df_clean['age'].min()}..{df_clean['age'].max()}], "
                f"HH Size [{df_clean['household_size'].min()}..{df_clean['household_size'].max()}], "
                f"Satisfaction [{df_clean['satisfaction_score'].min()}..{df_clean['satisfaction_score'].max()}]"
            ),
        }
    )

    # 4. Unique respondent_id
    id_ok = bool(df_clean["respondent_id"].is_unique and df_clean["respondent_id"].notna().all())
    checks.append(
        {
            "check": "Primary Key Uniqueness (respondent_id)",
            "passed": id_ok,
            "details": f"Unique IDs={df_clean['respondent_id'].nunique()}/{len(df_clean)}",
        }
    )

    # 5. Clean categorical completeness (no accidental NaNs in clean columns)
    clean_cat_cols = [c for c in df_clean.columns if c.endswith("_clean") or c.endswith("_status")]
    null_clean = {c: int(df_clean[c].isna().sum()) for c in clean_cat_cols if df_clean[c].isna().sum() > 0}
    checks.append(
        {
            "check": "Standardised Categorical Completeness",
            "passed": len(null_clean) == 0,
            "details": f"Nulls in clean/status columns: {null_clean}" if null_clean else "0 unexpected nulls",
        }
    )

    all_passed = all(c["passed"] for c in checks)
    return {
        "all_passed": all_passed,
        "checks": checks,
        "df_clean": df_clean,
    }


def generate_data_quality_report(validation_result: Dict[str, object]) -> Path:
    """Write `reports/data_quality_report.md` summarizing validation checks and status distributions."""
    df = validation_result["df_clean"]
    checks = validation_result["checks"]

    status_cols = [
        ("usage_frequency_status", "Usage Frequency"),
        ("before_defecation_status", "Before-Toilet Practice"),
        ("accessibility_status", "Accessibility"),
        ("water_supply_status", "Water Supply"),
        ("toilet_condition_status", "Toilet Condition"),
        ("maintenance_role_status", "Maintenance Role"),
        ("women_safety_status", "Women's Safety"),
        ("cleanliness_improved_status", "Cleanliness Perception"),
        ("disease_reduction_status", "Disease Reduction Perception"),
        ("children_less_sick_status", "Children's Health Perception"),
        ("pregnant_elderly_reduced_diff_status", "Pregnant/Elderly Difficulty Reduction"),
        ("open_defecation_reduced_status", "Open Defecation Change"),
        ("toilet_preference_status", "Toilet Preference"),
        ("encourage_neighbours_status", "Encourage Neighbours"),
    ]

    lines = [
        "# Data Quality & Validation Report",
        "",
        f"**Dataset:** `data/processed/cleaned_data.csv` (`n = {len(df)}` respondents, `{df.shape[1]}` columns including clean variables, validity statuses, defect flags, and preserved raw non-PII responses)",
        "**Raw Source Preserved:** `data/raw/raw_data.xlsx` & `data/raw/raw_survey_responses.csv`",
        "",
        "---",
        "",
        "## 1. Automated Validation Suite Results",
        "",
        "| Validation Check | Status | Details |",
        "| --- | --- | --- |",
    ]
    for c in checks:
        badge = "PASS" if c["passed"] else "FAIL"
        lines.append(f"| {c['check']} | {badge} | {c['details']} |")

    lines.extend(
        [
            "",
            "---",
            "",
            "## 2. Separation of Valid, Ambiguous, and Not-Applicable Responses",
            "",
            "Rather than treating placeholder text (`Not there`, `Drainage problem`, `Demolished`, `Yes` in a `Who` field) as substantive category answers or imputing them as negative, every analytical column is paired with a status column:",
            "",
            "| Analytical Variable | Valid | Valid (Caveated / Unaware) | Not Applicable | Ambiguous / Inconsistent |",
            "| --- | ---: | ---: | ---: | ---: |",
        ]
    )

    for col, label in status_cols:
        vc = df[col].value_counts().to_dict()
        v_cnt = vc.get("Valid", 0) + vc.get("Valid (Mapped from Reason)", 0)
        vc_cnt = vc.get("Valid (Caveated)", 0) + vc.get("Valid (Unaware)", 0)
        na_cnt = vc.get("Not Applicable", 0)
        amb_cnt = vc.get("Ambiguous", 0) + vc.get("Inconsistent / Dual-Toilet", 0)
        lines.append(f"| {label} | {v_cnt} | {vc_cnt} | {na_cnt} | {amb_cnt} |")

    lines.extend(
        [
            "",
            "---",
            "",
            "## 3. Ownership Typology Breakdown (`n = 52`)",
            "",
            "| Ownership Typology | Count | % of Sample |",
            "| --- | ---: | ---: |",
        ]
    )
    for typ, cnt in df["toilet_ownership_typology"].value_counts().items():
        pct = round(cnt / len(df) * 100, 1)
        lines.append(f"| {typ} | {cnt} | {pct}% |")

    flagged = df[df["consistency_flag"].fillna("No Flag") != "No Flag"][
        ["respondent_id", "toilet_ownership_typology", "usage_frequency_clean", "satisfaction_score", "consistency_flag"]
    ]
    lines.extend(
        [
            "",
            "---",
            "",
            f"## 4. Cross-Column Logical Inconsistencies Flagged (`{len(flagged)}` records)",
            "",
            "| Respondent ID | Ownership Typology | Usage Frequency | Satisfaction | Consistency Flag |",
            "| --- | --- | --- | ---: | --- |",
        ]
    )
    for _, r in flagged.iterrows():
        lines.append(
            f"| {r['respondent_id']} | {r['toilet_ownership_typology']} | {r['usage_frequency_clean']} | {r['satisfaction_score']} | {r['consistency_flag']} |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 5. Enumerator Coding Pattern Note",
            "",
            "| Enumerator Coding Pattern | Count | % of Sample |",
            "| --- | ---: | ---: |",
        ]
    )
    for pat, cnt in df["enumerator_coding_pattern"].value_counts().items():
        lines.append(f"| {pat} | {cnt} | {round(cnt / len(df) * 100, 1)}% |")

    out_path = PROJECT_ROOT / "reports" / "data_quality_report.md"
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Data quality report written: {out_path}")
    return out_path


if __name__ == "__main__":
    res = validate_cleaned_dataset()
    for c in res["checks"]:
        print(f"[{'PASS' if c['passed'] else 'FAIL'}] {c['check']}: {c['details']}")
    if not res["all_passed"]:
        raise SystemExit(1)
    generate_data_quality_report(res)
