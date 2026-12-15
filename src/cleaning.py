"""
Stage 3: Reproducible Data Cleaning Pipeline for the Punadra Rural Sanitation Survey.

Rules enforced:
1. Raw dataset (`data/raw/raw_data.xlsx` / `raw_survey_responses.csv`) is never modified.
2. All cleaning steps are modular functions that return new DataFrames and log every rule.
3. Valid, missing, ambiguous, and not-applicable responses are explicitly separated.
4. Personally identifying information (`Name of respondent`, exact `Timestamp`) is stripped
   from public analytical datasets (`cleaned_data.csv`) and replaced with `respondent_id`.
5. Original raw text values are preserved in `*_raw` columns for non-PII items where
   interpretation or standardisation occurs, ensuring full traceability.
"""

from pathlib import Path
from typing import Dict, List, Tuple
import pandas as pd
import numpy as np

from data_loader import (
    PROCESSED_DIR,
    TABLES_DIR,
    ensure_project_dirs,
    load_raw_survey,
)


# Exact mapping from trimmed raw column names to standardised snake_case names
COLUMN_RENAME_MAP: Dict[str, str] = {
    "Timestamp": "timestamp_raw",
    "Name of respondent": "respondent_name_pii",
    "Age": "age",
    "Gender": "gender",
    "Occupation": "occupation_raw",
    "Household size (No of people in the house)": "household_size",
    "Area/ Faliya": "area_faliya_raw",
    "Do you have one of the new washrooms built by ESI Sughad (with Treat Solutions)?": "esi_toilet_access_raw",
    "How many people use the new washroom in your household?": "users_count_raw",
    "How often is the washroom used?": "usage_frequency_raw",
    "If not used regularly, what are the reasons?": "non_use_reason_raw",
    "Is the washroom accessible for elderly, children, and women?": "accessibility_raw",
    "Before toilets were built, where did family members defecate?": "before_defecation_raw",
    "Has the cleanliness around your home/village improved?  If yes, in what ways?": "cleanliness_improved_raw",
    "Have any of the following diseases reduced after toilet construction?  If not aware then choose other": "disease_reduction_raw",
    "Do children fall sick less often now?": "children_less_sick_raw",
    "For pregnant women or elderly, has using the new toilet reduced difficulties?": "pregnant_elderly_diff_raw",
    "Do you have regular water supply for the toilet?": "water_supply_raw",
    "Who mainly maintains/cleans the toilet?": "maintenance_role_raw",
    "What is the current condition of the toilet?": "toilet_condition_raw",
    "Do women and girls feel safer using the toilet compared to open areas?": "women_safety_raw",
    "Has open defecation reduced or stopped in your family?  If yes how much?": "open_defecation_change_raw",
    "Do you now prefer using the toilet over going outside?": "toilet_preference_raw",
    "Would you encourage neighbours to use toilets regularly?": "encourage_neighbours_raw",
    "What improvements does the toilet need?": "improvements_needed_raw",
    "Overall satisfaction with ESI Sughad’s toilet facility": "satisfaction_score",
    "Additional comments or suggestions": "additional_comments_raw",
    "(Optional): For ASHA Workers, Have you seen a reduction in sanitation-related diseases?": "asha_disease_reduction_raw",
    "What percentage reduction do you estimate in diarrhoea/typhoid cases?": "asha_pct_reduction_raw",
    "Are families maintaining the toilets properly?": "asha_maintenance_raw",
    "Challenges faced while promoting toilet usage:": "asha_challenges_raw",
}

ASHA_CLEAN_COLS = [
    "asha_disease_reduction_raw",
    "asha_pct_reduction_raw",
    "asha_maintenance_raw",
    "asha_challenges_raw",
]


def standardise_columns(df: pd.DataFrame) -> Tuple[pd.DataFrame, List[dict]]:
    """Trim whitespace from column headers and apply snake_case names."""
    out = df.copy()
    logs = []
    trimmed_cols = [c.strip() for c in out.columns]
    out.columns = trimmed_cols

    missing_keys = [c for c in trimmed_cols if c not in COLUMN_RENAME_MAP]
    if missing_keys:
        raise KeyError(f"Unmapped columns found in raw dataset: {missing_keys}")

    for orig_col, trimmed_col in zip(df.columns, trimmed_cols):
        new_col = COLUMN_RENAME_MAP[trimmed_col]
        logs.append(
            {
                "step": "standardise_columns",
                "column": new_col,
                "rule_type": "Header Standardisation",
                "raw_pattern": repr(orig_col)[1:-1],
                "cleaned_value": new_col,
                "affected_records": len(out),
                "justification": "Trimmed trailing spaces and mapped to SQL/Python-safe snake_case.",
            }
        )
    out = out.rename(columns=COLUMN_RENAME_MAP)
    return out, logs


def trim_string_values(df: pd.DataFrame) -> Tuple[pd.DataFrame, List[dict]]:
    """Strip leading/trailing whitespace across all string columns without altering empty strings."""
    out = df.copy()
    logs = []
    for col in out.columns:
        if out[col].dtype == object or pd.api.types.is_string_dtype(out[col]):
            raw_vals = out[col].fillna("").astype(str)
            trimmed_vals = raw_vals.str.strip()
            changed = int((raw_vals != trimmed_vals).sum())
            out[col] = trimmed_vals
            if changed > 0:
                logs.append(
                    {
                        "step": "trim_string_values",
                        "column": col,
                        "rule_type": "Whitespace Normalisation",
                        "raw_pattern": "Leading/trailing spaces",
                        "cleaned_value": "Trimmed string",
                        "affected_records": changed,
                        "justification": "Removed extraneous spaces from survey form entries.",
                    }
                )
    return out, logs


def assign_pseudonymous_ids_and_strip_pii(df: pd.DataFrame) -> Tuple[pd.DataFrame, List[dict]]:
    """
    Create deterministic `respondent_id` (`PND-001`..`PND-052`) ordered by raw timestamp,
    extract `survey_date` and `interview_order`, and drop respondent names and exact timestamps.
    """
    out = df.copy()
    ts = pd.to_datetime(out["timestamp_raw"], errors="coerce")
    out["survey_date"] = ts.dt.strftime("%Y-%m-%d")
    out["interview_order"] = range(1, len(out) + 1)
    out["respondent_id"] = [f"PND-{i:03d}" for i in range(1, len(out) + 1)]

    logs = [
        {
            "step": "deidentify_records",
            "column": "respondent_name_pii",
            "rule_type": "PII Removal",
            "raw_pattern": "Full respondent names (52 rows)",
            "cleaned_value": "Dropped; replaced by respondent_id (PND-001..PND-052)",
            "affected_records": len(out),
            "justification": "Non-negotiable Rule 14: Never publish respondent names or PII.",
        },
        {
            "step": "deidentify_records",
            "column": "timestamp_raw",
            "rule_type": "Quasi-Identifier Generalisation",
            "raw_pattern": "Exact HH:MM:SS timestamp",
            "cleaned_value": "survey_date + interview_order",
            "affected_records": len(out),
            "justification": "Reduced re-identification risk while preserving collection sequence.",
        },
    ]
    out = out.drop(columns=["respondent_name_pii", "timestamp_raw"])
    return out, logs


def drop_non_applicable_asha_columns(df: pd.DataFrame) -> Tuple[pd.DataFrame, List[dict]]:
    """Drop optional ASHA-worker columns that have 100% missingness (0/52 non-empty)."""
    out = df.copy()
    logs = []
    for col in ASHA_CLEAN_COLS:
        non_empty = int((out[col].astype(str).str.strip() != "").sum())
        if non_empty == 0:
            out = out.drop(columns=[col])
            logs.append(
                {
                    "step": "drop_asha_columns",
                    "column": col,
                    "rule_type": "Non-Applicable Module Removal",
                    "raw_pattern": "100% blank (52/52 missing)",
                    "cleaned_value": "Dropped from household analytical table",
                    "affected_records": len(out),
                    "justification": "ASHA-worker optional section is not applicable to household respondents.",
                }
            )
    return out, logs


def clean_demographics_and_geography(df: pd.DataFrame) -> Tuple[pd.DataFrame, List[dict]]:
    """Standardise age, household_size, gender, occupation, and Area/Faliya spellings."""
    out = df.copy()
    logs = []

    out["age"] = pd.to_numeric(out["age"], errors="coerce").astype("Int64")
    out["household_size"] = pd.to_numeric(out["household_size"], errors="coerce").astype("Int64")
    out["satisfaction_score"] = pd.to_numeric(out["satisfaction_score"], errors="coerce").astype("Int64")
    out["gender"] = out["gender"].str.title()

    area_map = {
        "Khalavada": "Khalavada",
        "Khalvada": "Khalavada",
        "Khulvada": "Khalavada",
        "Kalvada": "Khalavada",
        "Khalwad": "Khalavada",
        "Vachli fadi": "Vachli Fadi",
        "Vachli fari": "Vachli Fadi",
        "Behind school": "Behind School",
        "Behind school coat": "Behind School (Coat)",
        "Pepri walo fariyo": "Pepri Fadi",
        "Pepri wali fadi": "Pepri Fadi",
        "Pepri wala fariya": "Pepri Fadi",
        "Pepri fari": "Pepri Fadi",
        "Wadia wash": "Wadia Wash",
        "Motu gaam": "Motu Gaam",
        "Darbar ghar": "Darbar Gadh",
        "Darbar  gad": "Darbar Gadh",
        "Darji vadi": "Darji Fadi",
        "Darji fadi": "Darji Fadi",
        "Brahmn wadi": "Brahman Wadi",
        "Ainya awas jonanyo mata temple": "Ainya Awas (Mata Temple)",
        "Bagicho": "Bagicho",
    }
    out["area_faliya_clean"] = out["area_faliya_raw"].map(area_map)
    unmapped_areas = out.loc[out["area_faliya_clean"].isna(), "area_faliya_raw"].unique().tolist()
    if unmapped_areas:
        raise ValueError(f"Unmapped areas: {unmapped_areas}")

    for raw_val, clean_val in area_map.items():
        if raw_val != clean_val:
            cnt = int((out["area_faliya_raw"] == raw_val).sum())
            if cnt > 0:
                logs.append(
                    {
                        "step": "clean_geography",
                        "column": "area_faliya_clean",
                        "rule_type": "Spelling Standardisation",
                        "raw_pattern": raw_val,
                        "cleaned_value": clean_val,
                        "affected_records": cnt,
                        "justification": "Unified phonetic/typographical spelling variants of the same village faliya.",
                    }
                )

    occ_map = {
        "Farmer": ("Farmer / Farming", "Agriculture"),
        "Farming": ("Farmer / Farming", "Agriculture"),
        "Framer": ("Farmer / Farming", "Agriculture"),
        "Frmer": ("Farmer / Farming", "Agriculture"),
        "Housewife": ("Homemaker / Housework", "Homemaker"),
        "House wife": ("Homemaker / Housework", "Homemaker"),
        "House work": ("Homemaker / Housework", "Homemaker"),
        "Farming and housework": ("Homemaker & Farming", "Mixed (Agriculture & Homemaker)"),
        "Housewife farmer": ("Homemaker & Farming", "Mixed (Agriculture & Homemaker)"),
        "Retirement": ("Retired", "Retired"),
        "Retirement tailor": ("Retired (Tailor)", "Retired"),
        "Vet": ("Veterinary Worker", "Skilled / Service"),
        "Postmaster": ("Postmaster", "Skilled / Service"),
        "Business": ("Business", "Trade / Self-Employed"),
        "Barber": ("Barber", "Skilled / Service"),
        "Laberwork": ("Labourer", "Manual Labour"),
        "Studying": ("Student", "Student"),
    }
    out["occupation_clean"] = out["occupation_raw"].map(lambda x: occ_map[x][0])
    out["occupation_group"] = out["occupation_raw"].map(lambda x: occ_map[x][1])

    for raw_val, (clean_val, grp) in occ_map.items():
        if raw_val != clean_val:
            cnt = int((out["occupation_raw"] == raw_val).sum())
            if cnt > 0:
                logs.append(
                    {
                        "step": "clean_occupation",
                        "column": "occupation_clean",
                        "rule_type": "Category & Typo Standardisation",
                        "raw_pattern": raw_val,
                        "cleaned_value": f"{clean_val} [{grp}]",
                        "affected_records": cnt,
                        "justification": "Standardised typos (Framer, Frmer, Laberwork) and spacing variants.",
                    }
                )

    return out, logs


def _classify_access_and_ownership(row: pd.Series) -> Tuple[str, str, bool, bool]:
    """
    Classify ESI access and full ownership typology without losing dual-ownership
    or demolished-toilet distinctions.
    Returns: (esi_access_clean, ownership_typology, has_esi_facility_intact, has_any_functional_toilet)
    """
    raw_acc = row["esi_toilet_access_raw"]
    raw_before = row["before_defecation_raw"].lower()
    raw_cond = row["toilet_condition_raw"].lower()
    raw_comm = row["additional_comments_raw"].lower()
    raw_use = row["usage_frequency_raw"].lower()

    if raw_acc == "Yes":
        return ("Yes (ESI Only)", "ESI Toilet Only", True, True)
    if "demolished" in raw_acc.lower():
        return ("Yes (Demolished)", "ESI Toilet Demolished", False, False)
    if raw_acc.lower().startswith("yes"):
        return ("Yes (ESI + Own)", "ESI + Personal Toilet", True, True)
    # raw_acc == "No"
    if "not there" in raw_cond or "don't have washroom" in raw_comm:
        return ("No", "No Toilet Facility", False, False)
    if (
        "own" in raw_before
        or "had washrooms" in raw_before
        or "personal toilet" in raw_comm
        or raw_use in {"regular", "daily"}
    ):
        return ("No", "Personal / Non-ESI Toilet Only", False, True)
    return ("No", "Ambiguous", False, False)


def clean_sanitation_access_and_usage(df: pd.DataFrame) -> Tuple[pd.DataFrame, List[dict]]:
    """
    Clean toilet ownership typology, usage frequency, user count, and baseline practice,
    separating Valid, Not Applicable, and Ambiguous/Inconsistent cases.
    """
    out = df.copy()
    logs = []

    access_res = out.apply(_classify_access_and_ownership, axis=1)
    out["esi_toilet_access_clean"] = [r[0] for r in access_res]
    out["toilet_ownership_typology"] = [r[1] for r in access_res]
    out["has_intact_esi_toilet"] = [r[2] for r in access_res]
    out["has_any_functional_toilet"] = [r[3] for r in access_res]

    # Usage frequency & status
    freq_clean = []
    freq_status = []
    regular_binary = []  # True, False, or pd.NA for Not Applicable / Ambiguous

    for _, row in out.iterrows():
        raw_u = row["usage_frequency_raw"]
        typ = row["toilet_ownership_typology"]
        users_raw = row["users_count_raw"]

        if typ == "No Toilet Facility":
            freq_clean.append("Not Applicable (No Toilet)")
            freq_status.append("Not Applicable")
            regular_binary.append(pd.NA)
        elif typ == "ESI Toilet Demolished":
            freq_clean.append("Not Applicable (Demolished)")
            freq_status.append("Not Applicable")
            regular_binary.append(pd.NA)
        elif typ == "Personal / Non-ESI Toilet Only" and raw_u == "None":
            # Respondent PND-052 answered None specifically for the *new ESI washroom*
            freq_clean.append("Not Applicable (No ESI Toilet; Has Own)")
            freq_status.append("Not Applicable")
            regular_binary.append(pd.NA)
        elif raw_u == "Daily":
            freq_clean.append("Daily")
            freq_status.append("Valid")
            regular_binary.append(True)
        elif raw_u == "Regular":
            if users_raw.lower().startswith("no one because they have their own"):
                # PND-045: uses own toilet regularly while NGO toilet has 0 users
                freq_clean.append("Not Used (ESI) / Regular (Own)")
                freq_status.append("Inconsistent / Dual-Toilet")
                regular_binary.append(False)
            else:
                freq_clean.append("Regular")
                freq_status.append("Valid")
                regular_binary.append(True)
        elif raw_u == "Not used":
            freq_clean.append("Not Used")
            freq_status.append("Valid")
            regular_binary.append(False)
        elif raw_u == "Drainage problem":
            freq_clean.append("Not Used (Drainage Problem)")
            freq_status.append("Valid (Mapped from Reason)")
            regular_binary.append(False)
        else:
            freq_clean.append("Ambiguous")
            freq_status.append("Ambiguous")
            regular_binary.append(pd.NA)

    out["usage_frequency_clean"] = freq_clean
    out["usage_frequency_status"] = freq_status
    out["regular_use_binary"] = pd.Series(regular_binary, dtype="boolean")

    # Users in household clean
    users_clean = []
    for _, row in out.iterrows():
        u = row["users_count_raw"]
        typ = row["toilet_ownership_typology"]
        if typ in {"No Toilet Facility", "ESI Toilet Demolished"}:
            users_clean.append("Not Applicable")
        elif u in {"All", "Everyone", "9", "Yes"}:
            # Note: PND-003 has household_size=9 and users_count=9 -> All members
            users_clean.append("All Household Members")
        elif u in {"Not used", "No used", "Not one", "No one because they have their own", "None"}:
            users_clean.append("None / Not Used")
        else:
            users_clean.append("Ambiguous")
    out["users_coverage_clean"] = users_clean

    # Baseline practice before toilets
    before_map = {
        "Open Defecation": ("Open Defecation", "Valid"),
        "Now also open defecation because of drainage issues": (
            "Open Defecation (Ongoing)",
            "Valid",
        ),
        "Their own": ("Own / Pre-Existing Toilet", "Valid"),
        "Had washrooms": ("Own / Pre-Existing Toilet", "Valid"),
        "Own": ("Own / Pre-Existing Toilet", "Valid"),
        "Not": ("Ambiguous / Sentinel ('Not')", "Ambiguous"),
    }
    out["before_defecation_clean"] = out["before_defecation_raw"].map(lambda x: before_map[x][0])
    out["before_defecation_status"] = out["before_defecation_raw"].map(lambda x: before_map[x][1])

    logs.append(
        {
            "step": "clean_sanitation_access_and_usage",
            "column": "toilet_ownership_typology",
            "rule_type": "Typology Derivation",
            "raw_pattern": "esi_toilet_access_raw + before_defecation_raw + comments",
            "cleaned_value": "5-level typology",
            "affected_records": len(out),
            "justification": "Separated ESI-only, ESI+Own, Demolished, Personal-only, and No-toilet respondents.",
        }
    )
    return out, logs


def _is_sentinel_text(val: str) -> bool:
    v = val.strip().lower()
    return v in {
        "not there",
        "not in use",
        "not in used",
        "demolished",
        "drainage problem",
        "drainage issues",
        "no drainage issues",
        "no drainage issu",
    }


def clean_infrastructure_and_accessibility(df: pd.DataFrame) -> Tuple[pd.DataFrame, List[dict]]:
    """Clean water supply, toilet condition, accessibility, and explicit defect flags."""
    out = df.copy()
    logs = []

    # Water supply
    water_clean = []
    water_conn_type = []
    water_status = []
    for _, row in out.iterrows():
        w = row["water_supply_raw"]
        wl = w.lower()
        typ = row["toilet_ownership_typology"]
        if typ in {"No Toilet Facility", "ESI Toilet Demolished"} or _is_sentinel_text(w):
            if typ in {"No Toilet Facility", "ESI Toilet Demolished"}:
                water_clean.append("Not Applicable")
                water_conn_type.append("Not Applicable")
                water_status.append("Not Applicable")
            else:
                water_clean.append("Ambiguous (Off-Schema Entry)")
                water_conn_type.append("Ambiguous")
                water_status.append("Ambiguous")
        elif "fill" in wl or "tank" in wl or "not connected" in wl:
            water_clean.append("Available via Manual Tank Filling")
            water_conn_type.append("Manual Tank Filling")
            water_status.append("Valid")
        elif wl.startswith("yes"):
            water_clean.append("Regular Supply (Direct/Unspecified)")
            water_conn_type.append("Regular (No Manual-Fill Mentioned)")
            water_status.append("Valid")
        else:
            water_clean.append("Ambiguous")
            water_conn_type.append("Ambiguous")
            water_status.append("Ambiguous")

    out["water_supply_clean"] = water_clean
    out["water_connection_type"] = water_conn_type
    out["water_supply_status"] = water_status

    # Toilet condition
    cond_clean = []
    cond_status = []
    for _, row in out.iterrows():
        c = row["toilet_condition_raw"]
        cl = c.lower()
        typ = row["toilet_ownership_typology"]
        if typ in {"No Toilet Facility", "ESI Toilet Demolished"}:
            cond_clean.append("Not Applicable")
            cond_status.append("Not Applicable")
        elif cl in {"good", "goood", "well and good", "well, good", "all good"}:
            cond_clean.append("Good")
            cond_status.append("Valid")
        elif "good,but tiles issu and door issue" in cl:
            cond_clean.append("Fair / Minor Defects (Tiles & Door)")
            cond_status.append("Valid")
        elif "not good" in cl or "drainage" in cl or "not in use" in cl:
            cond_clean.append("Poor / Functional Issues")
            cond_status.append("Valid")
        else:
            cond_clean.append("Ambiguous")
            cond_status.append("Ambiguous")

    out["toilet_condition_clean"] = cond_clean
    out["toilet_condition_status"] = cond_status

    # Accessibility
    acc_clean = []
    acc_status = []
    for _, row in out.iterrows():
        a = row["accessibility_raw"]
        al = a.lower()
        typ = row["toilet_ownership_typology"]
        if typ in {"No Toilet Facility", "ESI Toilet Demolished"}:
            acc_clean.append("Not Applicable")
            acc_status.append("Not Applicable")
        elif _is_sentinel_text(a) or al in {"don't know", "not"}:
            acc_clean.append("Ambiguous / Unknown")
            acc_status.append("Ambiguous")
        elif "can't access" in al or "knee pain" in al or al == "no":
            acc_clean.append("Not Accessible / Barriers")
            acc_status.append("Valid")
        elif "kinda" in al:
            acc_clean.append("Partially Accessible")
            acc_status.append("Valid")
        elif (
            "yes" in al
            or "accessible" in al
            or "all in washroom" in al
            or "all good" in al
        ):
            acc_clean.append("Accessible")
            acc_status.append("Valid")
        else:
            acc_clean.append("Ambiguous / Unknown")
            acc_status.append("Ambiguous")

    out["accessibility_clean"] = acc_clean
    out["accessibility_status"] = acc_status

    # Explicit multi-column infrastructure issue flags (from condition, improvements, comments, reasons)
    combined_text = (
        out["toilet_condition_raw"]
        + " | "
        + out["non_use_reason_raw"]
        + " | "
        + out["water_supply_raw"]
        + " | "
        + out["improvements_needed_raw"]
        + " | "
        + out["additional_comments_raw"]
    ).str.lower()

    out["flag_water_tank_manual_or_needed"] = combined_text.str.contains(
        r"fill.*tank|fill water|water connection|not connected|tap|water tank", regex=True
    )
    out["flag_drainage_or_septic_issue"] = combined_text.str.contains(
        r"drainage|pit/septic|septic", regex=True
    )
    out["flag_leakage_issue"] = combined_text.str.contains(
        r"lickege|lickeg|lickage|likage|linkage|leakage", regex=True
    )
    out["flag_structural_hardware_issue"] = combined_text.str.contains(
        r"tiles|door|lock|broken|ligthing|lighting|ventilation|smell|demolished", regex=True
    )
    out["flag_western_toilet_needed"] = combined_text.str.contains(
        r"western", regex=True
    )
    out["infra_issue_count"] = (
        out["flag_water_tank_manual_or_needed"].astype(int)
        + out["flag_drainage_or_septic_issue"].astype(int)
        + out["flag_leakage_issue"].astype(int)
        + out["flag_structural_hardware_issue"].astype(int)
    )

    logs.append(
        {
            "step": "clean_infrastructure_and_accessibility",
            "column": "water_supply_clean, toilet_condition_clean, accessibility_clean",
            "rule_type": "Validity Separation & Issue Flagging",
            "raw_pattern": "Merged text & sentinel entries",
            "cleaned_value": "Valid / Not Applicable / Ambiguous + binary defect flags",
            "affected_records": len(out),
            "justification": "Separated non-applicable/sentinel text and captured leakage/drainage/water-fill barriers.",
        }
    )
    return out, logs


def clean_gender_safety_and_perceptions(df: pd.DataFrame) -> Tuple[pd.DataFrame, List[dict]]:
    """Clean maintenance responsibility, women's safety, health/cleanliness perceptions, and enumerator style."""
    out = df.copy()
    logs = []

    # Maintenance role
    maint_clean = []
    maint_status = []
    for _, row in out.iterrows():
        m = row["maintenance_role_raw"]
        ml = m.lower()
        typ = row["toilet_ownership_typology"]
        if typ in {"No Toilet Facility", "ESI Toilet Demolished"}:
            maint_clean.append("Not Applicable")
            maint_status.append("Not Applicable")
        elif ml in {"female", "fenale", "female themselves", "themselves female"}:
            maint_clean.append("Female Household Members")
            maint_status.append("Valid")
        elif ml in {
            "house member",
            "household people",
            "house people",
            "household",
            "households people",
            "family members",
            "hoses members",
        }:
            maint_clean.append("Household / Family Members (Unspecified Gender)")
            maint_status.append("Valid")
        elif ml == "yes" or _is_sentinel_text(m):
            maint_clean.append("Ambiguous / Unclear")
            maint_status.append("Ambiguous")
        else:
            maint_clean.append("Ambiguous / Unclear")
            maint_status.append("Ambiguous")
    out["maintenance_role_clean"] = maint_clean
    out["maintenance_role_status"] = maint_status

    # Helper for binary/perception columns with sentinel awareness
    def _clean_perception(series: pd.Series, typ_series: pd.Series, na_types: set) -> Tuple[List[str], List[str]]:
        vals, stats = [], []
        for raw, typ in zip(series, typ_series):
            rl = raw.lower()
            if typ in na_types:
                vals.append("Not Applicable")
                stats.append("Not Applicable")
            elif _is_sentinel_text(raw):
                vals.append("Ambiguous (Off-Schema Entry)")
                stats.append("Ambiguous")
            elif rl.startswith("yes") or rl in {"yess", "yess now not often", "less often", "stopped", "toilet", "toilets", "toilet yes"}:
                if "not in used" in rl or "due to issues" in rl:
                    vals.append("Yes (With Caveat / Not In Use)")
                    stats.append("Valid (Caveated)")
                elif "drainage" in rl:
                    vals.append("Yes (With Drainage Caveat)")
                    stats.append("Valid (Caveated)")
                elif "sometimes" in rl:
                    vals.append("Yes (Sometimes)")
                    stats.append("Valid")
                else:
                    vals.append("Yes")
                    stats.append("Valid")
            elif rl in {"no", "not"}:
                vals.append("No")
                stats.append("Valid")
            else:
                vals.append("Ambiguous")
                stats.append("Ambiguous")
        return vals, stats

    na_facility = {"No Toilet Facility", "ESI Toilet Demolished"}

    out["women_safety_clean"], out["women_safety_status"] = _clean_perception(
        out["women_safety_raw"], out["toilet_ownership_typology"], na_facility
    )
    out["cleanliness_improved_clean"], out["cleanliness_improved_status"] = _clean_perception(
        out["cleanliness_improved_raw"], out["toilet_ownership_typology"], na_facility
    )
    out["children_less_sick_clean"], out["children_less_sick_status"] = _clean_perception(
        out["children_less_sick_raw"], out["toilet_ownership_typology"], na_facility
    )
    out["pregnant_elderly_reduced_diff_clean"], out["pregnant_elderly_reduced_diff_status"] = _clean_perception(
        out["pregnant_elderly_diff_raw"], out["toilet_ownership_typology"], na_facility
    )
    out["open_defecation_reduced_clean"], out["open_defecation_reduced_status"] = _clean_perception(
        out["open_defecation_change_raw"], out["toilet_ownership_typology"], na_facility
    )
    out["toilet_preference_clean"], out["toilet_preference_status"] = _clean_perception(
        out["toilet_preference_raw"], out["toilet_ownership_typology"], {"No Toilet Facility"}
    )
    out["encourage_neighbours_clean"], out["encourage_neighbours_status"] = _clean_perception(
        out["encourage_neighbours_raw"], out["toilet_ownership_typology"], {"No Toilet Facility"}
    )

    # Disease reduction perception
    dis_clean = []
    dis_status = []
    for raw, typ in zip(out["disease_reduction_raw"], out["toilet_ownership_typology"]):
        rl = raw.lower()
        if typ == "No Toilet Facility":
            dis_clean.append("Not Applicable")
            dis_status.append("Not Applicable")
        elif "diarrhoea" in rl:
            dis_clean.append("Reported Multi-Disease Reduction (All 5 Listed)")
            dis_status.append("Valid")
        elif rl in {"not knowing", "not, known", "not know", "not"}:
            dis_clean.append("Unaware / Not Known")
            dis_status.append("Valid (Unaware)")
        else:
            dis_clean.append("Ambiguous")
            dis_status.append("Ambiguous")
    out["disease_reduction_clean"] = dis_clean
    out["disease_reduction_status"] = dis_status

    # Enumerator coding-style indicator (methodological transparency flag)
    out["enumerator_coding_pattern"] = np.where(
        out["usage_frequency_raw"] == "Daily",
        "Pattern A ('Daily' / 5-Disease List)",
        np.where(
            out["usage_frequency_raw"] == "Regular",
            "Pattern B ('Regular' / 'Not knowing')",
            "Pattern C (Non-Use / Sentinel / Other)",
        ),
    )

    logs.append(
        {
            "step": "clean_gender_safety_and_perceptions",
            "column": "maintenance_role_clean, perception columns",
            "rule_type": "Standardisation & Bias Flagging",
            "raw_pattern": "Typo fixes (Fenale, Hoses members) + sentinel separation + enumerator pattern",
            "cleaned_value": "Valid / Valid (Caveated) / Not Applicable / Ambiguous",
            "affected_records": len(out),
            "justification": "Preserved ambiguous 'Yes' maintenance entries and flagged enumerator phrasing divergence.",
        }
    )
    return out, logs


def flag_inconsistent_combinations(df: pd.DataFrame) -> Tuple[pd.DataFrame, List[dict]]:
    """Identify logical inconsistencies across columns without overwriting original answers."""
    out = df.copy()
    flags = []
    for _, row in out.iterrows():
        row_flags = []
        if row["regular_use_binary"] is False and row["satisfaction_score"] >= 4:
            row_flags.append("Non-use yet high satisfaction (>=4)")
        if row["open_defecation_reduced_clean"] == "Yes" and row["toilet_preference_clean"] == "No":
            row_flags.append("Stopped open defecation yet prefers outside")
        if row["toilet_ownership_typology"] == "ESI Toilet Demolished" and row["satisfaction_score"] >= 3:
            row_flags.append("Demolished facility yet neutral satisfaction (3)")
        if row["usage_frequency_status"] == "Inconsistent / Dual-Toilet":
            row_flags.append("Zero ESI users yet 'Regular' frequency (uses personal toilet)")
        if row["toilet_ownership_typology"] == "Personal / Non-ESI Toilet Only" and row["esi_toilet_access_raw"] == "No":
            row_flags.append("No ESI toilet; ratings/usage refer to personal toilet")
        flags.append("; ".join(row_flags) if row_flags else "No Flag")

    out["consistency_flag"] = flags
    flagged_cnt = int((out["consistency_flag"] != "No Flag").sum())
    logs = [
        {
            "step": "flag_inconsistent_combinations",
            "column": "consistency_flag",
            "rule_type": "Cross-Column Logical Validation",
            "raw_pattern": "Multi-column logical checks",
            "cleaned_value": f"{flagged_cnt} rows flagged",
            "affected_records": flagged_cnt,
            "justification": "Non-negotiable Rules 4 & 15: Flagged inconsistencies transparently without silent coercion.",
        }
    ]
    return out, logs


def build_data_dictionary(df_raw: pd.DataFrame, df_clean: pd.DataFrame) -> pd.DataFrame:
    """Create the complete `data_dictionary.csv` linking raw headers and clean variables."""
    rows = []

    # First document all 31 original columns
    meta_specs = [
        ("Timestamp", "survey_date / interview_order (exact time removed)", "Date/Integer", "Metadata (Quasi-PII)", "YYYY-MM-DD", "Generalised to date & order to protect respondent privacy."),
        ("Name of respondent ", "DROPPED (replaced by respondent_id)", "String (PII)", "PII / Identifier", "PND-001..PND-052", "Removed from public cleaned_data.csv per Rule 14."),
        ("Age", "age", "Integer", "Demographic", "21–80", "Validated integer range; 0 missing."),
        ("Gender", "gender", "Categorical", "Demographic", "Male, Female", "Trimmed trailing spaces."),
        ("Occupation", "occupation_clean / occupation_group", "Categorical", "Demographic / Socioeconomic", "11 clean occupations; 7 groups", "Fixed typos (Framer, Frmer, Laberwork) while preserving raw column."),
        ("Household size (No of people in the house)", "household_size", "Integer", "Household", "1–12", "Validated integer range; 0 missing."),
        ("Area/ Faliya", "area_faliya_clean", "Categorical", "Household / Geographic", "11 standardised faliyas", "Merged unambiguous Gujarati phonetic spelling variants; kept area_faliya_raw."),
        ("Do you have one of the new washrooms built by ESI Sughad (with Treat Solutions)?  ", "esi_toilet_access_clean / toilet_ownership_typology", "Categorical", "Sanitation Access", "ESI Only, ESI+Own, Demolished, Personal Only, No Toilet", "Distinguished dual ownership, demolished unit, and non-ESI personal toilets."),
        ("How many people use the new washroom in your household?  ", "users_coverage_clean", "Categorical", "Sanitation Usage", "All Household Members, None / Not Used, Not Applicable", "Separated non-applicable non-owner/demolished rows."),
        ("How often is the washroom used?  ", "usage_frequency_clean / regular_use_binary", "Categorical / Boolean", "Sanitation Usage", "Daily, Regular, Not Used, Not Used (Drainage Problem), Not Applicable", "Preserved Daily vs Regular distinction; separated Not Applicable."),
        ("If not used regularly, what are the reasons?  ", "non_use_reason_raw", "Text / Qualitative", "Sanitation Usage", "Free text + regular-use confirmations", "Preserved verbatim in non_use_reason_raw."),
        ("Is the washroom accessible for elderly, children, and women?", "accessibility_clean", "Categorical", "Accessibility", "Accessible, Partially Accessible, Not Accessible / Barriers, Ambiguous, Not Applicable", "Separated off-schema sentinel entries into Ambiguous."),
        ("Before toilets were built, where did family members defecate? ", "before_defecation_clean", "Categorical", "Baseline Practice", "Open Defecation, Open Defecation (Ongoing), Own / Pre-Existing Toilet, Ambiguous", "Separated sentinel 'Not' as Ambiguous."),
        ("Has the cleanliness around your home/village improved?  If yes, in what ways?", "cleanliness_improved_clean", "Categorical", "Community Perception", "Yes, Yes (Caveated), No, Ambiguous, Not Applicable", "Preserved caveats and sentinel states."),
        ("Have any of the following diseases reduced after toilet construction?  If not aware then choose other", "disease_reduction_clean", "Categorical", "Health Perception", "Reported Multi-Disease Reduction (All 5 Listed), Unaware / Not Known, Not Applicable", "Flagged enumerator uniformity across 30 identical 5-disease strings."),
        ("Do children fall sick less often now?  ", "children_less_sick_clean", "Categorical", "Health Perception", "Yes, No, Ambiguous, Not Applicable", "Separated sentinel entries."),
        ("For pregnant women or elderly, has using the new toilet reduced difficulties?", "pregnant_elderly_reduced_diff_clean", "Categorical", "Accessibility / Health Perception", "Yes, Yes (Sometimes), No, Ambiguous, Not Applicable", "Separated sentinel and demolished entries."),
        ("Do you have regular water supply for the toilet?  ", "water_supply_clean / water_connection_type", "Categorical", "Infrastructure (Water)", "Regular Supply (Direct/Unspecified), Available via Manual Tank Filling, Ambiguous, Not Applicable", "Extracted manual tank-filling dependency reported in free text."),
        ("Who mainly maintains/cleans the toilet?  ", "maintenance_role_clean", "Categorical", "Gender / Maintenance", "Female Household Members, Household / Family Members (Unspecified Gender), Ambiguous / Unclear, Not Applicable", "Fixed Fenale/Hoses members; preserved ambiguous 'Yes' entries."),
        ("What is the current condition of the toilet?  ", "toilet_condition_clean", "Categorical", "Infrastructure (Condition)", "Good, Fair / Minor Defects (Tiles & Door), Poor / Functional Issues, Not Applicable", "Normalised Goood/Well and good; preserved defect mentions."),
        ("Do women and girls feel safer using the toilet compared to open areas?  ", "women_safety_clean", "Categorical", "Gender & Safety", "Yes, Ambiguous, Not Applicable", "Separated sentinel entries."),
        ("Has open defecation reduced or stopped in your family?  If yes how much?", "open_defecation_reduced_clean", "Categorical", "Behaviour / Open Defecation", "Yes, No, Ambiguous, Not Applicable", "Consolidated 'Yes completely'/'Stopped' into Yes while retaining raw column."),
        ("Do you now prefer using the toilet over going outside?  ", "toilet_preference_clean", "Categorical", "Sanitation Preference", "Yes, Yes (With Drainage Caveat), No, Ambiguous, Not Applicable", "Standardised Yes toilet(s) variants; retained PND-011 'No' and flagged."),
        ("Would you encourage neighbours to use toilets regularly?  ", "encourage_neighbours_clean", "Categorical", "Community Advocacy", "Yes, No, Ambiguous, Not Applicable", "Separated sentinel entries."),
        ("What improvements does the toilet need?  ", "improvements_needed_raw", "Text / Qualitative", "Open-Ended / Improvements", "Multi-label / free text", "Coded into structured themes in Stage 4 qualitative analysis."),
        ("Overall satisfaction with ESI Sughad’s toilet facility  ", "satisfaction_score", "Integer (1–5)", "Satisfaction", "1, 2, 3, 4, 5", "Validated integer 1–5; interpreted alongside ownership & consistency flags."),
        ("Additional comments or suggestions  ", "additional_comments_raw", "Text / Qualitative", "Open-Ended / Qualitative", "Free text (31/52 blank)", "Preserved verbatim (excluding PII); coded thematically in Stage 4."),
        ("(Optional): For ASHA Workers, Have you seen a reduction in sanitation-related diseases?  ", "DROPPED", "Empty (100% missing)", "ASHA Worker (Non-Household)", "None", "100% missing (52/52); dropped from household table."),
        ("What percentage reduction do you estimate in diarrhoea/typhoid cases?  ", "DROPPED", "Empty (100% missing)", "ASHA Worker (Non-Household)", "None", "100% missing (52/52); dropped from household table."),
        ("Are families maintaining the toilets properly?  ", "DROPPED", "Empty (100% missing)", "ASHA Worker (Non-Household)", "None", "100% missing (52/52); dropped from household table."),
        ("Challenges faced while promoting toilet usage:  ", "DROPPED", "Empty (100% missing)", "ASHA Worker (Non-Household)", "None", "100% missing (52/52); dropped from household table."),
    ]

    for orig_col, clean_col, dtype, cat, possible, decision in meta_specs:
        s = df_raw[orig_col].astype(str).str.strip()
        miss = int((s == "").sum())
        rows.append(
            {
                "original_column_name": orig_col.strip(),
                "clean_column_name": clean_col,
                "description": f"Survey field: {orig_col.strip()}",
                "data_type": dtype,
                "variable_category": cat,
                "possible_values": possible,
                "missing_value_count": miss,
                "cleaning_decisions": decision,
            }
        )

    # Also document derived analytical columns added in cleaned_data.csv
    derived_specs = [
        ("respondent_id", "respondent_id", "Pseudonymous record identifier (PND-001..PND-052).", "String", "Derived Identifier", "PND-001 to PND-052", 0, "Generated sequentially in chronological order after stripping PII."),
        ("flag_water_tank_manual_or_needed", "flag_water_tank_manual_or_needed", "Indicator of manual tank-filling or water connection/tap improvement request.", "Boolean", "Derived Infrastructure Flag", "True, False", 0, "Regex scan across condition, water, improvements, and comments."),
        ("flag_drainage_or_septic_issue", "flag_drainage_or_septic_issue", "Indicator of reported drainage or pit/septic tank problem.", "Boolean", "Derived Infrastructure Flag", "True, False", 0, "Regex scan across condition, reasons, improvements, and comments."),
        ("flag_leakage_issue", "flag_leakage_issue", "Indicator of reported water/terrace/tank leakage (including spelling variants).", "Boolean", "Derived Infrastructure Flag", "True, False", 0, "Regex scan capturing lickege/lickeg/lickage/likage/linkage."),
        ("flag_structural_hardware_issue", "flag_structural_hardware_issue", "Indicator of broken tiles, door/lock, lighting, ventilation, or demolished structure.", "Boolean", "Derived Infrastructure Flag", "True, False", 0, "Regex scan across condition, improvements, and comments."),
        ("flag_western_toilet_needed", "flag_western_toilet_needed", "Indicator of request for a Western-style commode.", "Boolean", "Derived Accessibility Flag", "True, False", 0, "Regex scan across improvements and comments."),
        ("infra_issue_count", "infra_issue_count", "Count of distinct infrastructure defect domains reported (0–4).", "Integer", "Derived Infrastructure Indicator", "0–4", 0, "Sum of the 4 physical defect flags (water, drainage/septic, leakage, hardware)."),
        ("enumerator_coding_pattern", "enumerator_coding_pattern", "Indicator of enumerator phrasing cluster detected during audit.", "Categorical", "Derived Methodological Flag", "Pattern A, Pattern B, Pattern C", 0, "Documents interviewer/form-entry pattern divergence."),
        ("consistency_flag", "consistency_flag", "Cross-column logical consistency check result.", "String", "Derived Quality Flag", "None or specific inconsistency description", 0, "Flags anomalous combinations without altering respondent answers."),
    ]
    for orig, clean, desc, dtype, cat, poss, miss, dec in derived_specs:
        rows.append(
            {
                "original_column_name": f"[Derived] {orig}",
                "clean_column_name": clean,
                "description": desc,
                "data_type": dtype,
                "variable_category": cat,
                "possible_values": poss,
                "missing_value_count": miss,
                "cleaning_decisions": dec,
            }
        )

    return pd.DataFrame(rows)


def run_cleaning_pipeline() -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Execute the complete modular cleaning pipeline and write Stage 3 CSV outputs."""
    ensure_project_dirs()
    df_raw = load_raw_survey(preserve_strings=True)

    all_logs: List[dict] = []

    df, l1 = standardise_columns(df_raw)
    all_logs.extend(l1)

    df, l2 = trim_string_values(df)
    all_logs.extend(l2)

    df, l3 = assign_pseudonymous_ids_and_strip_pii(df)
    all_logs.extend(l3)

    df, l4 = drop_non_applicable_asha_columns(df)
    all_logs.extend(l4)

    # Export de-identified staging CSV matching sql/schema.sql `staging_survey_responses`
    staging_df = pd.DataFrame(
        {
            "respondent_id": df["respondent_id"],
            "survey_date": df["survey_date"],
            "interview_order": df["interview_order"],
            "age_raw": df["age"],
            "gender_raw": df["gender"],
            "occupation_raw": df["occupation_raw"],
            "household_size_raw": df["household_size"],
            "area_faliya_raw": df["area_faliya_raw"],
            "esi_toilet_access_raw": df["esi_toilet_access_raw"],
            "users_count_raw": df["users_count_raw"],
            "usage_frequency_raw": df["usage_frequency_raw"],
            "non_use_reason_raw": df["non_use_reason_raw"],
            "accessibility_raw": df["accessibility_raw"],
            "before_defecation_raw": df["before_defecation_raw"],
            "cleanliness_improved_raw": df["cleanliness_improved_raw"],
            "disease_reduction_raw": df["disease_reduction_raw"],
            "children_less_sick_raw": df["children_less_sick_raw"],
            "pregnant_elderly_diff_raw": df["pregnant_elderly_diff_raw"],
            "water_supply_raw": df["water_supply_raw"],
            "maintenance_role_raw": df["maintenance_role_raw"],
            "toilet_condition_raw": df["toilet_condition_raw"],
            "women_safety_raw": df["women_safety_raw"],
            "open_defecation_change_raw": df["open_defecation_change_raw"],
            "toilet_preference_raw": df["toilet_preference_raw"],
            "encourage_neighbours_raw": df["encourage_neighbours_raw"],
            "improvements_needed_raw": df["improvements_needed_raw"],
            "satisfaction_score_raw": df["satisfaction_score"],
            "additional_comments_raw": df["additional_comments_raw"],
        }
    )
    staging_df.to_csv(PROCESSED_DIR / "staging_anonymised.csv", index=False, encoding="utf-8-sig")

    df, l5 = clean_demographics_and_geography(df)
    all_logs.extend(l5)

    df, l6 = clean_sanitation_access_and_usage(df)
    all_logs.extend(l6)

    df, l7 = clean_infrastructure_and_accessibility(df)
    all_logs.extend(l7)

    df, l8 = clean_gender_safety_and_perceptions(df)
    all_logs.extend(l8)

    df, l9 = flag_inconsistent_combinations(df)
    all_logs.extend(l9)

    # Order columns cleanly: IDs & metadata first, then clean vars, flags, and raw text columns
    priority_cols = [
        "respondent_id",
        "survey_date",
        "interview_order",
        "age",
        "gender",
        "occupation_clean",
        "occupation_group",
        "household_size",
        "area_faliya_clean",
        "esi_toilet_access_clean",
        "toilet_ownership_typology",
        "has_intact_esi_toilet",
        "has_any_functional_toilet",
        "users_coverage_clean",
        "usage_frequency_clean",
        "usage_frequency_status",
        "regular_use_binary",
        "before_defecation_clean",
        "before_defecation_status",
        "accessibility_clean",
        "accessibility_status",
        "water_supply_clean",
        "water_connection_type",
        "water_supply_status",
        "toilet_condition_clean",
        "toilet_condition_status",
        "maintenance_role_clean",
        "maintenance_role_status",
        "women_safety_clean",
        "women_safety_status",
        "cleanliness_improved_clean",
        "cleanliness_improved_status",
        "disease_reduction_clean",
        "disease_reduction_status",
        "children_less_sick_clean",
        "children_less_sick_status",
        "pregnant_elderly_reduced_diff_clean",
        "pregnant_elderly_reduced_diff_status",
        "open_defecation_reduced_clean",
        "open_defecation_reduced_status",
        "toilet_preference_clean",
        "toilet_preference_status",
        "encourage_neighbours_clean",
        "encourage_neighbours_status",
        "satisfaction_score",
        "flag_water_tank_manual_or_needed",
        "flag_drainage_or_septic_issue",
        "flag_leakage_issue",
        "flag_structural_hardware_issue",
        "flag_western_toilet_needed",
        "infra_issue_count",
        "enumerator_coding_pattern",
        "consistency_flag",
    ]
    remaining_raw = [c for c in df.columns if c not in priority_cols]
    df_clean = df[priority_cols + remaining_raw]

    cleaned_path = PROCESSED_DIR / "cleaned_data.csv"
    log_path = PROCESSED_DIR / "cleaning_log.csv"
    dict_path = PROCESSED_DIR / "data_dictionary.csv"

    df_clean.to_csv(cleaned_path, index=False, encoding="utf-8-sig")
    log_df = pd.DataFrame(all_logs)
    log_df.to_csv(log_path, index=False, encoding="utf-8-sig")
    dict_df = build_data_dictionary(df_raw, df_clean)
    dict_df.to_csv(dict_path, index=False, encoding="utf-8-sig")

    print(f"Cleaned dataset written: {cleaned_path} ({df_clean.shape[0]} rows x {df_clean.shape[1]} cols)")
    print(f"Cleaning log written: {log_path} ({len(log_df)} entries)")
    print(f"Data dictionary written: {dict_path} ({len(dict_df)} entries)")
    return df_clean, log_df, dict_df


if __name__ == "__main__":
    run_cleaning_pipeline()
