# ESI SUGHEAD — Rural Development Impact Analytics: Power BI Dashboard Design

**Dashboard Title:** `ESI SUGHEAD — Rural Development Impact Analytics` (ESI Sughad Initiatives)  
**Data Sources:**
- `data/processed/cleaned_data.csv` (Punadara Sanitation Survey, `n = 52`)
- `outputs/tables/qualitative_coded_records.csv` (Sanitation Qualitative Bridge Table)
- `data/processed/pdf_solar_report_metrics.csv` (Bhanpur & Sankapura Solar Report Aggregate Metrics, `SRC-03`)
- `data/processed/pdf_sanitation_report_metrics.csv` (Punadara Sanitation Report Benchmarks, `SRC-02`)

> **Desktop Execution Note:** Power BI `.pbix` compilation requires Power BI Desktop on Windows GUI. Follow the exact Power Query import steps and visual specifications below to assemble all four pages reproducibly.

---

## Page 1: Sanitation Overview (Punadara, `SRC-01` & `SRC-02` Context)

**Slicers:** `area_faliya_clean`, `toilet_ownership_typology`, `enumerator_coding_pattern`

| Visual | Type | Axis / Dimension | Measure(s) | Filters | Interpretation |
| --- | --- | --- | --- | --- | --- |
| P1-K1 | KPI Card | — | `Sanitation Responses` | None | `52` survey respondents (`2025-12-03`; respondent-level). |
| P1-K2 | KPI Card | — | `ESI Access Rate %` / `Any Functional Toilet %` | None | `86.5%` ESI assigned (`84.6%` intact); `96.2%` have some functional toilet. |
| P1-K3 | KPI Card | — | `Regular Use Rate % (Intact ESI)` | None | `88.6%` (`39/44`) intact ESI owners report daily/regular use; `5` do not use the ESI unit. |
| P1-K4 | KPI Card | — | `Sanitation Mean Satisfaction` + `Sanitation Median Satisfaction` | None | Mean `4.33 / 5.0`, Median `5.0` (note PDF `SRC-02` reports Mean `4.21`, `n=150`). |
| P1-K5 | KPI Card | — | `Perceived Cleanliness Improved % (Applicable)` | None | `96.0%` (`48/50`, self-reported). |
| P1-K6 | KPI Card | — | `Perceived Women Safety Improved % (Applicable)` | None | `94.0%` (`47/50`, self-reported). |
| P1-V1 | Clustered Column | X: `satisfaction_score` (1–5) | `Sanitation Responses` | None | Shows ceiling skew (`29` score 5, `16` score 4) plus `7` low/neutral ratings (`1–3`). |
| P1-V2 | Horizontal Bar | Y: `toilet_ownership_typology` | `Sanitation Responses` | None | Separates ESI Only (`39`), Personal Only (`6`), ESI+Own (`5`), Demolished (`1`), No Toilet (`1`). |
| P1-V3 | Stacked Bar | Y: `usage_frequency_clean` | `Sanitation Responses` | None | Displays Daily (`29`), Regular (`15`), Not Used variants (`5`), and Not Applicable (`3`). |

---

## Page 2: Sanitation Infrastructure

**Slicers:** `area_faliya_clean`, `water_connection_type`, `toilet_condition_clean`

| Visual | Type | Axis / Dimension | Measure(s) | Filters | Interpretation |
| --- | --- | --- | --- | --- | --- |
| P2-K1 | KPI Card | — | `Manual Water Tank Filling % (Valid Water)` | None | `25.5%` (`12/47` valid) manually fill water tanks (no direct main pipeline). |
| P2-K2 | KPI Card | — | `Leakage Issue Count` | None | `12` respondents (`23.1%`) report terrace/tank leakage. |
| P2-K3 | KPI Card | — | `Drainage or Septic Issue Count` | None | `9` respondents (`17.3%`) report drainage/septic issues (`p = 0.00005` link with non-use). |
| P2-V1 | Bar Chart | Y: `water_connection_type` | `Sanitation Responses` | `water_supply_status <> "Not Applicable"` | Direct/unspecified (`35`) vs. Manual Tank Filling (`12`) vs. Ambiguous sentinel (`3`). |
| P2-V2 | Bar Chart | Y: `toilet_condition_clean` | `Sanitation Responses` | `toilet_condition_status = "Valid"` | Good (`43`), Fair (`1`), Poor (`6` — includes all `5` intact ESI non-users). |
| P2-V3 | Matrix / Clustered Bar | Y: `area_faliya_clean` | `Leakage Issue Count`, `Drainage or Septic Issue Count`, `Hardware / Structural Issue Count`, `Water or Tap Issue Count` | None | Pinpoints **Khalavada** as holding `100%` of leakage (`12/12`), drainage (`9/9`), and hardware (`5/5`) defects. |
| P2-V4 | Bar Chart | Y: `accessibility_clean` | `Sanitation Responses` + `Western Commode Requested Count` | None | `44` accessible, `2` barriers (elderly/knee pain), `1` partial; `4` Western commode requests. |
| P2-V5 | Horizontal Bar | Y: `qualitative_themes_bridge[theme_name]` | `Sanitation Theme Mentions` | None | Ranks requested improvements (`TH1` Water `22`, `TH2` Leakage `12`, `TH3` Drainage `9`, etc.). |

---

## Page 3: Solar Energy Overview (Bhanpur & Sankapura, `SRC-03`)

> **Mandatory Visual Banner:** *"Metrics on this page reflect aggregate statistics extracted from the Solar Impact Assessment PDF (Dec 9, 2025; n = 70 surveyed households across Bhanpur & Sankapura). Financial and CO2 figures are report projections rather than metered utility readings."*

**Slicers:** `geography` (`Bhanpur`, `Sankapura`, `Combined`)

| Visual | Type | Axis / Dimension | Measure(s) | Filters | Interpretation |
| --- | --- | --- | --- | --- | --- |
| P3-K1 | KPI Card | — | `Solar Houses Installed` | None | `105` completed (`95` Bhanpur, `10` Sankapura; `23.7%` of `443` total houses). |
| P3-K2 | KPI Card | — | `Solar Houses Awaiting Pipeline` | None | `200` households awaiting installation (`180` Bhanpur, `20` Sankapura). |
| P3-K3 | KPI Card | — | `Solar Projected Annual Savings (105 Installed, INR)` | None | `₹6,30,000/yr` projected (`₹6,000/yr` per household; 40–50% bill reduction). |
| P3-K4 | KPI Card | — | `Solar Mean Satisfaction (n=44 Installed)` | None | `4.32 / 5.00` (`84.1%` satisfied/very satisfied). |
| P3-K5 | KPI Card | — | `Solar Supportive Attitude % (n=70)` | None | `68.6%` (`48/70`) supportive in Table 6 (`p.15–16`; vs. `65%` cited in Abstract `p.1`). |
| P3-V1 | Clustered Column | X: `metric` (`Installed`, `Awaiting`, `Interested`, `Declined`) | `Solar Metric Value` (Legend: `geography`) | `domain = "Adoption Status"`, `geography IN {"Bhanpur", "Sankapura"}` | Compares pipeline scale between Bhanpur (`335` houses) and Sankapura (`40` active). |
| P3-V2 | Horizontal Bar | Y: `metric` | `Solar Metric Value` | `domain = "Energy Quality (n=70)"` | Outage reliability (`60.0%`), fewer voltage fluctuations (`54.3%`), night power (`50.0%`), study (`44.3%`), safety (`40.0%`). |
| P3-V3 | Multi-Row Card / Table | Columns: `metric`, `value`, `unit_or_denominator`, `pdf_page_ref` | — | `domain IN {"Cost Model", "Environmental Impact"}` | Displays `1.2–1.5 tons CO2/HH/yr`, Sankapura `10,000+` trees (`75+ tons/yr`), `1.5M L/yr` thermal water saved, and flags cost-table discrepancy (`₹78k + ₹50k > ₹95k`). |

---

## Page 4: Intervention Priorities (Cross-Initiative)

**Slicers:** `area_faliya_clean` (Sanitation), `domain` (Solar Challenges)

| Visual | Type | Axis / Dimension | Measure(s) | Filters | Interpretation |
| --- | --- | --- | --- | --- | --- |
| P4-K1 | KPI Card | — | `Sanitation Priority Households (Tiers 2-4)` | None | `18` households (`34.6%` of `52`) requiring structural repair, drainage resolution, or new construction. |
| P4-V1 | Column + Line Combo | X: `infra_issue_count` (0–4) | Bar: `Sanitation Responses`; Line: `Sanitation Mean Satisfaction` | None | Visualises negative rank correlation ($\rho = -0.401$, `p = 0.0032`): defects drive lower satisfaction. |
| P4-V2 | Horizontal Bar | Y: `qualitative_themes_bridge[theme_name]` | `Sanitation Theme Mentions` | None | Sanitation improvement priority ranking (`TH1–TH7`). |
| P4-V3 | Horizontal Bar | Y: `metric` | `Solar Metric Value` | `domain IN {"Technical Challenges (n=70)", "Financial & Trust Barriers (n=70)"}` | Ranks solar intervention priorities: delay anxiety (`12`), `₹50k` upfront cost (`9`), terrace space (`6`), political distrust (`5`), authenticity doubts (`4`). |
| P4-V4 | Action Matrix Table | Columns: `Initiative`, `Priority Area`, `Supporting Evidence`, `Recommended Action` | — | Curated Reference Table | Maps every quantitative/qualitative gap to specific engineering, financial, and M&E actions. |
