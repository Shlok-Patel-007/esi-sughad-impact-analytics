"""
Data loading, source inventory, and structured PDF benchmark extraction utilities
for the ESI Sughad End-to-End Impact Analytics project.

Sources covered:
1. Primary Sanitation Household Survey (`data/raw/raw_data.xlsx` / `raw_survey_responses.csv`, n=52)
2. Punadara Sanitation Impact Assessment PDF (26 pages, Dec 20, 2025; n=150 extrapolated to 505)
3. Bhanpur & Sankapura Solar Energy Impact Assessment PDF (35 pages, Dec 9, 2025; n=70)
"""

from pathlib import Path
from typing import Optional, Tuple
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
FIGURES_DIR = OUTPUTS_DIR / "figures"
TABLES_DIR = OUTPUTS_DIR / "tables"
REPORTS_DIR = PROJECT_ROOT / "reports"


def ensure_project_dirs() -> None:
    """Ensure all standard project directories exist."""
    for d in (RAW_DIR, PROCESSED_DIR, FIGURES_DIR, TABLES_DIR, REPORTS_DIR):
        d.mkdir(parents=True, exist_ok=True)


def load_raw_survey(
    file_path: Optional[Path] = None,
    preserve_strings: bool = False,
) -> pd.DataFrame:
    """Load the raw sanitation household survey dataset without altering the source."""
    if file_path is None:
        xlsx_path = RAW_DIR / "raw_data.xlsx"
        csv_path = RAW_DIR / "raw_survey_responses.csv"
        target = xlsx_path if xlsx_path.exists() else csv_path
    else:
        target = Path(file_path)

    if not target.exists():
        raise FileNotFoundError(f"Raw survey file not found: {target}")

    kwargs = {"dtype": str, "keep_default_na": False} if preserve_strings else {}
    if target.suffix.lower() in {".xlsx", ".xls"}:
        return pd.read_excel(target, engine="openpyxl", **kwargs)
    if target.suffix.lower() == ".csv":
        return pd.read_csv(target, encoding="utf-8-sig", **kwargs)
    raise ValueError(f"Unsupported file extension: {target.suffix}")


def load_cleaned_survey(file_path: Optional[Path] = None) -> pd.DataFrame:
    """Load the de-identified, cleaned sanitation household dataset."""
    target = Path(file_path) if file_path else PROCESSED_DIR / "cleaned_data.csv"
    if not target.exists():
        raise FileNotFoundError(f"Cleaned dataset not found: {target}")
    return pd.read_csv(target, encoding="utf-8-sig")


def build_source_inventory() -> pd.DataFrame:
    """
    Create the structured inventory across all three ESI Sughad source materials,
    explicitly documenting sample size, methodology, indicators, and limitations.
    """
    ensure_project_dirs()
    rows = [
        {
            "source_id": "SRC-01",
            "source_name": "Original Sanitation Household Survey (raw_data.xlsx / raw_survey_responses.csv)",
            "initiative": "Sanitation Initiative (ESI Sughad with Treat Solutions)",
            "geography": "Punadara village, Gujarat (11 standardised faliyas / areas)",
            "survey_period": "2025-12-03 (09:54:42 to 12:39:19)",
            "sample_size": "52 respondents (no household_id key; 0 ASHA workers)",
            "methodology": "Cross-sectional Google Form structured interview with open-ended text fields; observational self-reported data.",
            "variables_and_indicators": "31 raw columns: demographics, household size, faliya, ESI access, usage frequency, reasons, accessibility, baseline defecation, cleanliness, 5-disease perception, child illness, pregnant/elderly difficulty, water supply, maintenance role, condition, women's safety, open defecation change, preference, advocacy, improvements, satisfaction (1-5), comments, 4 empty ASHA columns.",
            "limitations": "Small sample (n=52); single-day cross-section; no household_id; 4 ASHA columns 100% blank; 5 off-schema sentinel rows; 100% collinearity between 2 enumerator coding patterns and maintenance/disease answers; self-reported perceptions only.",
        },
        {
            "source_id": "SRC-02",
            "source_name": "Detailed Impact Assessment Report: ESI Sughad & TTEC Foundation Sanitation Initiative (PDF, 26 pp.)",
            "initiative": "Sanitation Initiative (ESI Sughad & TTEC Foundation / Motif; 505 washrooms)",
            "geography": "Punadara, Gujarat (Khalavada, Vachli Fadi, Behind School, Darbar Gad, Motu Gaam, Other)",
            "survey_period": "2025-12-03 to 2025-12-10 (Report dated Dec 20, 2025)",
            "sample_size": "150 households claimed (29.7% of 505), linearly extrapolated to N=505; only first 20 rows printed in Table 14 (matching IDs 001-020 of SRC-01).",
            "methodology": "Stratified random sampling reported (95% CI, +/-5% MOE; +/-8% noted in Appendix E); SPSS 26.0; proportional scaling (Count/150 * 505); 5 village visits + qualitative testimonials.",
            "variables_and_indicators": "Demographics, adoption/regular use (92.1%), perceived disease reduction (diarrhoea 72.1%, typhoid 68.1%, worms 70.1%, skin 65.3%, dengue/malaria 37.4%), safety (90.1%), accessibility, water manual-fill (40.0%), drainage (15.4%), satisfaction (mean 4.21/5.00), 10 suggestion themes.",
            "limitations": "Full n=150 dataset not included in archive (only n=52 available in SRC-01); Table 1 (p.5) vs Appendix A.1 (p.14) area counts conflict internally; Table 14 codes 'Not knowing' from SRC-01 as 'No'; linear extrapolation ignores clustering; partner named TTEC Foundation vs Treat Solutions in SRC-01.",
        },
        {
            "source_id": "SRC-03",
            "source_name": "Comprehensive Impact Assessment Report: Solar Panel Initiative (PDF, 35 pp.)",
            "initiative": "Rooftop Solar Energy Initiative (Adani Solar 3 kW net-metered systems + Sankapura plantation)",
            "geography": "Bhanpur (335 houses) & Sankapura (108 total / 40 active houses), Mehsana District, Gujarat",
            "survey_period": "2025-12-05 to 2025-12-08 across 4 village visits (Report dated Dec 9, 2025)",
            "sample_size": "70 surveyed households (45 Bhanpur = 13.4%; 25 Sankapura = 62.5% active); 44 installed respondents in satisfaction Table 8; 28 installations directly inspected.",
            "methodology": "Gujarati structured interviews, direct inspection of 28 installations, cross-verification with local coordinator, proportional village extrapolation (+/-7% Bhanpur, +/-5% Sankapura MOE).",
            "variables_and_indicators": "Adoption pipeline (105 installed, 200 awaiting, 345 interested, 30 declined), cost & subsidy structure, projected bill savings (Rs 500/mo; Rs 6,000/yr; ROI 4-6 yrs), CO2 & water offsets, energy reliability (5 indicators), attitude (68.6% supportive), satisfaction (mean 4.32/5.00, n=44), technical & financial/trust barriers.",
            "limitations": "No household-level raw spreadsheet provided (aggregate report figures only); financial projections assume 40-50% bill reduction rather than metered billing logs; internal arithmetic discrepancies (Abstract '65% supportive' vs Table 6 '68.6%'; cost table Rs 78k subsidy + Rs 50k HH > Rs 95k system cost; Visit schedule p.3-4 vs Appendix A.2 p.24).",
        },
    ]
    inv_df = pd.DataFrame(rows)
    inv_df.to_csv(TABLES_DIR / "source_inventory.csv", index=False, encoding="utf-8-sig")
    return inv_df


def build_pdf_extracted_datasets() -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Create structured, non-PII CSV tables from the two impact assessment PDFs,
    preserving exact page references and flagging internal discrepancies.
    """
    ensure_project_dirs()

    # 1. Sanitation PDF extracted benchmarks (SRC-02)
    san_rows = [
        ("Demographics", "Age range", "21-80 years", "p. 4, 17", "Mean 52.4, Median 52.0, SD 16.2", "Matches SRC-01 range (21-80; mean 51.12, med 50.0)"),
        ("Demographics", "Gender: Male / Female", "78 M (52.0%) / 72 F (48.0%)", "p. 5 (Table 1)", "n=150", "SRC-01: 28 M (53.8%) / 24 F (46.2%)"),
        ("Access & Usage", "Households with ESI/TTEC toilets", "142 / 150 (94.7%)", "p. 6 (Table 2)", "Extrapolated: 478 / 505", "SRC-01: 45/52 (86.5% incl. 1 demolished) or 44/52 (84.6% intact)"),
        ("Access & Usage", "Regular toilet usage (daily/regular)", "138 / 150 (92.1%)", "p. 6 (Table 2)", "Extrapolated: 465 / 505 (82% daily, 10% regular)", "SRC-01: 39/44 (88.6% intact ESI) or 44/50 (88.0% any functional)"),
        ("Access & Usage", "All household members use toilet", "136 / 150 (90.7%)", "p. 6 (Table 2)", "Extrapolated: 458 / 505", "SRC-01: 43/50 functional or 38/44 intact ESI"),
        ("Access & Usage", "Toilet not used regularly", "12 / 150 (7.9% reported; 12/150=8.0%)", "p. 6 (Table 2)", "Extrapolated: 40 / 505", "SRC-01: 5/44 intact ESI non-users (11.4%) + 1 demolished"),
        ("Health Perceptions", "Reduced diarrhoea cases (self-reported)", "108 / 150 (72.1%)", "p. 6 (Table 3)", "Extrapolated: 364 / 505", "SRC-01: 30/51 (58.8%) selected 5-disease string; 21/51 unaware"),
        ("Health Perceptions", "Reduced typhoid incidence (self-reported)", "102 / 150 (68.1%)", "p. 6 (Table 3)", "Extrapolated: 344 / 505", "SRC-01: bundled in identical 5-disease multi-select (Pattern A=29/29)"),
        ("Health Perceptions", "Reduced intestinal worms (self-reported)", "105 / 150 (70.1%)", "p. 6 (Table 3)", "Extrapolated: 354 / 505", "SRC-01: bundled in identical 5-disease multi-select"),
        ("Health Perceptions", "Reduced skin infections (self-reported)", "98 / 150 (65.3%)", "p. 6 (Table 3)", "Extrapolated: 330 / 505", "SRC-01: bundled in identical 5-disease multi-select"),
        ("Health Perceptions", "Reduced dengue/malaria (self-reported)", "56 / 150 (37.4%)", "p. 6 (Table 3)", "Extrapolated: 189 / 505", "SRC-01: bundled in identical 5-disease multi-select"),
        ("Health Perceptions", "Children sick less often", "132 / 150 (88.1%)", "p. 6 (Table 3)", "Extrapolated: 445 / 505", "SRC-01: 46/50 applicable (92.0%)"),
        ("Health Perceptions", "Pregnant/elderly fewer difficulties", "123 / 150 (82.2%)", "p. 6 (Table 3)", "Extrapolated: 415 / 505", "SRC-01: 46/50 applicable (92.0%, incl. 1 sometimes)"),
        ("Safety & Access", "Women/girls feel safer", "135 / 150 (90.1%)", "p. 6 (Table 4)", "Extrapolated: 455 / 505", "SRC-01: 47/50 applicable (94.0%)"),
        ("Safety & Access", "Accessible for all members", "132 / 150 (88.1%)", "p. 6 (Table 4)", "Extrapolated: 445 / 505", "SRC-01: 44/47 valid (93.6%) or 44/50 applicable (88.0%)"),
        ("Community Impact", "Cleanliness around home improved", "141 / 150 (94.1%)", "p. 7 (Table 5)", "Extrapolated: 475 / 505", "SRC-01: 48/50 applicable (96.0%, incl. 2 caveated)"),
        ("Community Impact", "Open defecation reduced/stopped", "136 / 150 (90.7%)", "p. 7 (Table 5)", "Extrapolated: 458 / 505", "SRC-01: 46/50 applicable (92.0%)"),
        ("Community Impact", "Prefer toilet over open areas", "139 / 150 (92.9%)", "p. 7 (Table 5)", "Extrapolated: 469 / 505", "SRC-01: 48/51 applicable (94.1%, incl. 1 caveated)"),
        ("Community Impact", "Would encourage neighbours", "138 / 150 (92.1%)", "p. 7 (Table 5)", "Extrapolated: 465 / 505", "SRC-01: 48/51 applicable (94.1%)"),
        ("Infrastructure", "Regular water supply available", "115 / 150 (76.8%)", "p. 7 (Table 6)", "Extrapolated: 388 / 505", "SRC-01: 35/47 valid direct/unspecified (74.5%)"),
        ("Infrastructure", "Requires manual water filling", "60 / 150 (40.0%)", "p. 7-8 (Table 6, 8)", "Extrapolated: 202 / 505", "SRC-01: 12/47 valid (25.5%) or 12/52 (23.1%)"),
        ("Infrastructure", "Toilet condition good", "121 / 150 (80.8%)", "p. 7 (Table 6)", "Extrapolated: 408 / 505", "SRC-01: 43/50 valid (86.0%)"),
        ("Infrastructure", "Maintenance by women", "106 / 150 (70.7%)", "p. 7 (Table 6)", "Extrapolated: 357 / 505", "SRC-01: 27/44 valid (61.4%); confounded by Pattern A/B"),
        ("Technical Issues", "Drainage problems", "23 / 150 (15.4%)", "p. 8-9 (Table 7, 10)", "Extrapolated: 78 / 505 (68% Khalavada)", "SRC-01: 9/52 (17.3%), 100% in Khalavada"),
        ("Technical Issues", "Water leakage (terrace/tank)", "18 / 150 (12.1%)", "p. 8 (Table 7)", "Extrapolated: 61 / 505", "SRC-01: 12/52 (23.1%), 100% in Khalavada"),
        ("Technical Issues", "Tile breakage/issues", "9 / 150 (5.9%)", "p. 8 (Table 7)", "Extrapolated: 30 / 505", "SRC-01: captured within hardware issues (n=5 total)"),
        ("Technical Issues", "Door/lock problems", "7 / 150 (4.8%)", "p. 8 (Table 7)", "Extrapolated: 24 / 505", "SRC-01: 3 explicit door/lock mentions"),
        ("Satisfaction", "Overall Satisfaction Score (1-5)", "Mean 4.21 (SD 1.12, Med 4.0)", "p. 11, 17 (Table 13, 15)", "84.1% rated 4 or 5 (48.1% + 36.0%)", "SRC-01: Mean 4.33 (SD 0.98, Med 5.0); 86.5% rated 4 or 5"),
    ]
    san_pdf_df = pd.DataFrame(
        san_rows,
        columns=[
            "domain",
            "indicator",
            "pdf_reported_value",
            "pdf_page_ref",
            "extrapolation_or_notes",
            "comparison_with_primary_n52",
        ],
    )
    san_pdf_df.to_csv(PROCESSED_DIR / "pdf_sanitation_report_metrics.csv", index=False, encoding="utf-8-sig")

    # 2. Solar Energy PDF extracted dataset (SRC-03)
    solar_rows = [
        ("Village Profile", "Bhanpur", "Total houses in village", 335, "houses", "p. 3, 5", "Approx. 1,800 residents"),
        ("Village Profile", "Sankapura", "Total houses / active houses", 108, "houses (40 active)", "p. 3, 4, 7", "Approx. 200 residents; depopulated due to urban migration"),
        ("Survey Coverage", "Bhanpur", "Surveyed households", 45, "households (13.4% of 335)", "p. 3, 4 (Table 1)", "MOE +/-7% at 95% confidence"),
        ("Survey Coverage", "Sankapura", "Surveyed households", 25, "households (62.5% of 40 active)", "p. 3, 4 (Table 1)", "MOE +/-5% at 95% confidence; combined 70/443 = 15.8%"),
        ("Adoption Status", "Bhanpur", "Houses installed (completed)", 95, "houses (28.4% of 335)", "p. 10-11 (Table 1)", "Vendor: Adani Solar 3 kW monocrystalline"),
        ("Adoption Status", "Sankapura", "Houses installed (completed)", 10, "houses (25.0% of 40 active)", "p. 10-11 (Table 1)", "Slower early adoption"),
        ("Adoption Status", "Combined", "Houses installed (completed)", 105, "houses (23.7% of 443)", "p. 11 (Table 1)", "30.4% of 345 interested households"),
        ("Adoption Status", "Combined", "Awaiting installation (pipeline)", 200, "houses (45.1% of 443)", "p. 11 (Table 1)", "Bhanpur 180, Sankapura 20"),
        ("Adoption Status", "Combined", "Interested total", 345, "houses (77.9% of 443)", "p. 11 (Table 1)", "Bhanpur 310 (92.5%), Sankapura 35 (87.5% of active); p.23 states 91.4% overall"),
        ("Adoption Status", "Combined", "Resistant / declined", 30, "houses (6.8% of 443)", "p. 11 (Table 1)", "Bhanpur 25 (7.5%), Sankapura 5 (12.5% of active)"),
        ("Cost Model", "Combined", "Total system cost (Adani Solar 3 kW)", 95000, "INR", "p. 9 (4.2)", "vs Waaree Rs 85,000, Tata Power Rs 1,05,000"),
        ("Cost Model", "Combined", "Government subsidy", 78000, "INR (82.1% of base cost)", "p. 9-10 (4.2)", "Internal anomaly: Rs 78,000 + Rs 50,000 > Rs 95,000"),
        ("Cost Model", "Combined", "Household contribution (upfront)", 50000, "INR", "p. 9-10 (4.2)", "Text p.10 calls this 47.4%, though 50k/95k = 52.6%"),
        ("Cost Model", "Combined", "Net metering installation (donor-covered)", 3000, "INR", "p. 9-10 (4.2)", "Negotiated down from Rs 5,000"),
        ("Financial Impact", "Combined", "Average monthly bill before solar", 1000, "INR/month", "p. 11 (Table 2)", "Based on 150-200 units/month"),
        ("Financial Impact", "Combined", "Expected monthly bill after solar", 500, "INR/month", "p. 11 (Table 2)", "Projected 40-50% reduction"),
        ("Financial Impact", "Combined", "Projected annual savings per household", 6000, "INR/year", "p. 12 (Table 2)", "ROI period reported as 4-6 years"),
        ("Financial Impact", "Combined (105 HH)", "Extrapolated annual savings (installed)", 630000, "INR/year", "p. 12 (5.2)", "Rs 6,000 x 105 installed households"),
        ("Financial Impact", "Combined (345 HH)", "Projected annual savings (interested)", 2070000, "INR/year", "p. 12 (5.2)", "25-yr projected savings Rs 5,17,50,000+"),
        ("Environmental Impact", "Combined (105 HH)", "Estimated annual CO2 reduction (solar)", 141.75, "tons/year (126-157.5 range; p.13 cites 150+)", "p. 12-13 (Table 3)", "1.2-1.5 tons/HH/yr; midpoint 141.75"),
        ("Environmental Impact", "Combined (345 HH)", "Projected annual CO2 reduction (solar)", 465.75, "tons/year (414-517.5 range; p.13 cites 450+)", "p. 12-13 (Table 3)", "25-yr renewable generation 1.26 million kWh"),
        ("Environmental Impact", "Sankapura", "Trees planted & annual CO2 sequestration", 10000, "trees (75+ tons CO2/yr)", "p. 7-8, 13", "Combined w/ solar = 525+ tons CO2/yr projected; Rs 25k-50k carbon credit potential"),
        ("Environmental Impact", "Combined", "Thermal power water conservation", 1500000, "liters/year", "p. 13", "Based on 3-4 liters/kWh thermal water offset"),
        ("Energy Quality (n=70)", "Combined", "Better reliability during grid outages", 42, "households (60.0%)", "p. 14 (Table 4)", "Self-reported by surveyed households"),
        ("Energy Quality (n=70)", "Combined", "Fewer voltage fluctuations", 38, "households (54.3%)", "p. 14 (Table 4)", "Self-reported"),
        ("Energy Quality (n=70)", "Combined", "Reduced nighttime power issues", 35, "households (50.0%)", "p. 14 (Table 4)", "Self-reported"),
        ("Energy Quality (n=70)", "Combined", "Consistent power for studying (students)", 31, "households (44.3%)", "p. 15 (Table 4)", "Self-reported"),
        ("Energy Quality (n=70)", "Combined", "Improved appliance safety", 28, "households (40.0%)", "p. 15 (Table 4)", "Self-reported"),
        ("Community Attitude (n=70)", "Combined", "Supportive toward solar initiative", 48, "households (68.6%)", "p. 15-16 (Table 6)", "Bhanpur 30, Sankapura 18; Abstract p.1 says '65%'"),
        ("Community Attitude (n=70)", "Combined", "Neutral / undecided", 15, "households (21.4%)", "p. 15-16 (Table 6)", "Bhanpur 10, Sankapura 5"),
        ("Community Attitude (n=70)", "Combined", "Resistant / opposed", 7, "households (10.0%)", "p. 15-16 (Table 6)", "Bhanpur 5, Sankapura 2"),
        ("Satisfaction (n=44 installed)", "Combined", "Mean satisfaction score (1-5)", 4.32, "score / 5.00", "p. 17 (Table 8)", "5=23 (52.3%), 4=14 (31.8%), 3=5 (11.4%), 2=2 (4.5%)"),
        ("Maintenance (n=70)", "Combined", "Confident in basic maintenance", 68, "% of households", "p. 22 (8.2)", "32% request training; 34% aware of toll-free helpline"),
        ("Technical Challenges (n=70)", "Combined", "Terrace space limitations", 6, "households (8.6%)", "p. 18 (Table 9)", "Primarily older homes in Bhanpur"),
        ("Technical Challenges (n=70)", "Combined", "Panel authenticity doubts", 4, "households (5.7%)", "p. 18 (Table 9)", "Primarily in Sankapura (p.21 Table 11 notes 8%)"),
        ("Technical Challenges (n=70)", "Combined", "Meter quality concerns", 3, "households (4.3%)", "p. 18 (Table 9)", "Suspected second-hand/refurbished meters"),
        ("Technical Challenges (n=70)", "Combined", "Layout change requests", 3, "households (4.3%)", "p. 18 (Table 9)", "Water tanks / antennas / terrace usability"),
        ("Technical Challenges (n=70)", "Combined", "Wiring / connection issues", 2, "households (2.9%)", "p. 18 (Table 9)", "Medium severity"),
        ("Financial & Trust Barriers (n=70)", "Combined", "Fear of installation delays", 12, "households (17.1%)", "p. 19 (Table 10)", "Linked to defective truck shipment & team capacity"),
        ("Financial & Trust Barriers (n=70)", "Combined", "Hesitation in Rs 50,000 payment", 9, "households (12.9%)", "p. 19 (Table 10)", "Upfront lump sum vs Rs 1.2L-2.5L farm income"),
        ("Financial & Trust Barriers (n=70)", "Combined", "Political distrust", 5, "households (7.1%)", "p. 19-20 (Table 10)", "Opposition party affiliation / credit perception"),
        ("Financial & Trust Barriers (n=70)", "Combined", "Rumors of duplicate benefit claims", 4, "households (5.7%)", "p. 19-20 (Table 10)", "Disinformation regarding free/double subsidies"),
        ("Community Requests (n=70)", "Combined", "Financial flexibility (installments)", 24.3, "% of surveyed", "p. 16 (6.3)", "~17 households"),
        ("Community Requests (n=70)", "Combined", "Improved schedule communication", 24.3, "% of surveyed", "p. 16 (6.3)", "~17 households"),
        ("Community Requests (n=70)", "Combined", "Adani authenticity certificates", 21.4, "% of surveyed", "p. 16 (6.3)", "~15 households"),
        ("Community Requests (n=70)", "Combined", "Technical & maintenance support", 15.7, "% of surveyed", "p. 16 (6.3)", "~11 households"),
    ]
    solar_pdf_df = pd.DataFrame(
        solar_rows,
        columns=[
            "domain",
            "geography",
            "metric",
            "value",
            "unit_or_denominator",
            "pdf_page_ref",
            "notes_or_discrepancy",
        ],
    )
    solar_pdf_df.to_csv(PROCESSED_DIR / "pdf_solar_report_metrics.csv", index=False, encoding="utf-8-sig")
    return san_pdf_df, solar_pdf_df


if __name__ == "__main__":
    inv = build_source_inventory()
    san_df, solar_df = build_pdf_extracted_datasets()
    raw_df = load_raw_survey(preserve_strings=True)
    print(f"Source inventory: {len(inv)} sources")
    print(f"Raw sanitation survey: {raw_df.shape[0]} rows x {raw_df.shape[1]} cols")
    print(f"Extracted Sanitation PDF benchmarks: {len(san_df)} rows")
    print(f"Extracted Solar PDF benchmarks: {len(solar_df)} rows")
