# ESI Sughad — Rural Development Impact Analytics: Comprehensive Applied Research Report

**Initiatives Evaluated:**
1. **Sanitation Initiative (Punadara, Gujarat):** ESI Sughad with Treat Solutions / TTEC Foundation (`SRC-01` primary survey `n=52`; `SRC-02` 26-page impact report `n=150` → `505`).
2. **Rooftop Solar Energy & Plantation Initiative (Bhanpur & Sankapura, Mehsana, Gujarat):** ESI Sughad & Adani Solar (`SRC-03` 35-page impact report `n=70`).

---

## 1. Abstract

This applied analytics study integrates primary household survey data (`n = 52`, `31` raw variables) with two institutional impact assessment PDFs (`26` pages for Punadara sanitation; `35` pages for Bhanpur and Sankapura solar energy) to evaluate ESI Sughad's rural development outcomes, infrastructure gaps, and monitoring quality. Using conventional, reproducible Python (`pandas`, `scipy`, `statsmodels`, `matplotlib`, `seaborn`), PostgreSQL relational queries, and a four-page Power BI specification, we analyse both initiatives independently while transparently documenting source discrepancies without silent reconciliation.

In Punadara (`SRC-01`), `45/52` respondents (`86.5%`) were assigned an ESI toilet (`44` intact, `1` demolished), `6/52` (`11.5%`) rely on personal non-ESI toilets, and `1/52` (`1.9%`) lacks any toilet. Among intact ESI recipients (`n = 44`), `39` (`88.6%`, 95% Wilson CI: `76.0%–95.0%`) report regular or daily use, whereas `5` (`11.4%`) do not use the ESI facility—all `5` reporting drainage/septic issues (Fisher's exact `p = 0.00005`, Cramér's $V = 0.760$) and Poor condition (`p = 0.00001`, $V = 0.901$). All `12` terrace/tank leakage reports and all `9` drainage/septic complaints cluster in **Khalavada**. In Bhanpur and Sankapura (`SRC-03`), `105` solar systems (`95` Bhanpur, `10` Sankapura) are installed with `200` awaiting installation, `68.6%` (`48/70`) of surveyed households are supportive, and installed household satisfaction averages `4.32/5.00` (`n = 44`), tempered by installation-delay fears (`17.1%`) and upfront `₹50,000` payment barriers (`12.9%`). Cross-source auditing revealed substantive discrepancies—including `98` missing sanitation survey rows between `SRC-01` (`n=52`) and `SRC-02` (`n=150`), internal area/cost arithmetic conflicts inside both PDFs, and `100%` enumerator-pattern collinearity (`V = 1.000`) on sanitation maintenance and disease items—informing targeted engineering, financial, and M&E governance recommendations.

---

## 2. Introduction

Evaluating rural infrastructure initiatives requires looking beyond aggregate installation tallies to measure whether facilities remain functional, accessible, and actively used by households, and whether implementation reports accurately reflect underlying field data. ESI Sughad has supported two major rural infrastructure efforts in Gujarat: household washroom construction in Punadara and subsidized rooftop solar deployment in Bhanpur and Sankapura. This project brings together primary spreadsheet auditing, PDF benchmark extraction, non-parametric hypothesis testing, thematic qualitative coding, PostgreSQL database design, and Power BI dashboard engineering into one unified, reproducible portfolio.

---

## 3. Background

- **Punadara Sanitation Context (`SRC-01`, `SRC-02` pp. 1, 4, 18):** Punadara village historically experienced widespread open defecation (`90.2%` of valid `SRC-01` respondents reported open defecation prior to toilet access). ESI Sughad constructed washrooms (cited as `505` units in `SRC-02`, p. 1) in collaboration with implementation/funding partners (`Treat Solutions` in the survey instrument; `TTEC Foundation` / `Motif` in `SRC-02`, pp. 1, 18).
- **Bhanpur & Sankapura Solar Context (`SRC-03`, pp. 1–10):** In Mehsana district (`Bhanpur`: `335` houses, ~1,800 residents; `Sankapura`: `108` total / `40` active houses, ~200 residents), ESI Sughad partnered with a USA-based benefactor, a local village coordinator, and Adani Solar to deploy `3 kW` monocrystalline grid-tied rooftop systems with net metering (`₹95,000` quoted system cost, `₹78,000` government subsidy noted, `₹50,000` household contribution, `₹3,000` donor-covered net metering), alongside Sankapura's `10,000+` tree plantation (`p. 7–8`).

---

## 4. Research Objectives

1. Compile a complete, page-referenced inventory of all PDF reports and primary survey files, exposing methodological differences and internal arithmetic discrepancies without silent reconciliation.
2. Clean, validate, and de-identify the primary Punadara sanitation survey dataset (`SRC-01`) with explicit separation of valid, not-applicable, and ambiguous responses.
3. Conduct separate exploratory and statistical analyses for Sanitation (`SRC-01` & `SRC-02`) and Solar Energy (`SRC-03`), strictly honouring data granularity (no synthetic solar microdata).
4. Perform transparent qualitative thematic coding across sanitation open-ended responses and solar implementation challenges.
5. Engineer a PostgreSQL analytical schema, validation queries, 18 SQL queries, a 4-page Power BI specification, and evidence-linked recommendations.

---

## 5. Data Sources & Cross-Source Reconciliation

Detailed metadata for all three sources (`SRC-01`, `SRC-02`, `SRC-03`) is catalogued in [source_inventory.md](source_inventory.md) and `outputs/tables/source_inventory.csv`.

![Source Comparison](../outputs/figures/fig11_sanitation_report_vs_primary_survey.png)

Key documented discrepancies across sources:
1. **Sample Scope (`SRC-01` vs. `SRC-02`):** `SRC-01` contains `52` records collected on Dec 3, 2025 (`09:54`–`12:39`). `SRC-02` (`pp. 1, 14–16`) claims `150` surveys collected Dec 3–10, 2025 via the same Google Form (`https://forms.gle/g1DufApYEiNXskLD6`), linearly extrapolated (`× 505/150`) to `505` households. Rows `001–020` in `SRC-02` Table 14 (`p. 16`) match rows `1–20` of `SRC-01`, confirming `SRC-01` is the Dec 3 portion while the remaining `98` interviews are absent from the spreadsheet archive.
2. **Coding of Unawareness (`SRC-02` Table 14, `p. 16`):** Respondents `002, 004, 007, 011, 013, 016, 018, 020` answered `"Not knowing"` / `"Not"` in `SRC-01` on disease reduction, yet appear as `"No"` in `SRC-02` Table 14.
3. **Internal PDF Contradictions:** `SRC-02` Table 1 (`p. 5`) vs. Appendix A.1 (`p. 14`) disagree on area counts (`Vachli Fadi` `32` vs. `38`; `Other Areas` `0` vs. `18`). `SRC-03` (`p. 9–10`) states `₹95,000` system cost alongside `₹78,000` subsidy + `₹50,000` household contribution (`= ₹1,28,000`), and calls `₹50,000` `"47.4%"` (`50k/95k = 52.6%`); `SRC-03` Abstract (`p. 1`) says `"65% supportive"` whereas Table 6 (`p. 16`) reports `48/70 = 68.6%`.

---

## 6. Methodology

All analytical workflows follow conventional statistical and database engineering practices:
- **Denominator Discipline:** Percentages explicitly distinguish full sample (`n = 52`), intact ESI owners (`n = 44`), valid/applicable items (`n = 44–51`), and solar report denominators (`n = 70` surveyed, `n = 44` installed).
- **Non-Parametric & Exact Inference:** 95% Wilson score confidence intervals (`statsmodels`), two-sided Fisher's exact tests (`scipy.stats.fisher_exact`) where expected counts $< 5$ invalidate Pearson Chi-square, Mann–Whitney U (rank-biserial $r$), Kruskal–Wallis H ($\varepsilon^2$), and Spearman $\rho$.
- **Regression/ML Exclusion:** With only `5` intact ESI non-users and `7` satisfaction scores $\le 3$, multivariable logistic/ordinal regression violates minimum events-per-variable ($\text{EPV} \ge 10$) rules and is therefore withheld in favour of exact bivariate tests and a rule-based 5-tier Usability Indicator.

---

## 7. Data Cleaning (`SRC-01`)

Executed via `src/cleaning.py` and verified by `src/validation.py` (`reports/data_quality_report.md`):
- Preserved unmodified `raw_data.xlsx` and `raw_survey_responses.csv` in gitignored `data/raw/`.
- Stripped respondent names and exact timestamps, assigning `respondent_id` (`PND-001`–`PND-052`); dropped `4` 100%-empty ASHA columns (`cols 28–31`).
- Standardised `22` raw *faliya* spellings into `11` clean areas and `17` occupation variants while retaining raw columns.
- Separated `5` off-schema sentinel rows (`PND-009, 024, 025, 031, 038`), `3` ambiguous `"Yes"` maintenance replies, and `6` non-ESI personal-toilet owners; flagged `11` logical inconsistencies in `consistency_flag` (`98` rules logged in `cleaning_log.csv`; `5/5` validation checks passed).

![Data Quality Overview](../outputs/figures/fig01_missingness_and_data_quality.png)

---

## 8. Exploratory Analysis

### 8.1 Punadara Sanitation Initiative (`SRC-01`, `n = 52`)
- **Demographics:** Age `21–80` (mean `51.12`, median `50.0`, SD `15.60`); Gender `28` Male (`53.8%`), `24` Female (`46.2%`); Household size `1–12` (mean `5.27`, median `5.0`, SD `2.51`).
- **Access vs. Usage:** `39` ESI-only (`75.0%`), `5` ESI+Personal (`9.6%`), `1` ESI Demolished (`1.9%`), `6` Personal-only (`11.5%`), `1` No Toilet (`1.9%`). Among `44` intact ESI owners, `39` (`88.6%`, CI: `76.0%–95.0%`) use the ESI facility daily/regularly and `5` (`11.4%`) do not.
- **Infrastructure & Spatial Gaps:** `12/47` valid (`25.5%`) rely on manual tank filling; `12/52` (`23.1%`) report terrace/tank leakage; `9/52` (`17.3%`) report drainage/septic issues. **Khalavada (`n = 22`)** accounts for `100%` of leakage (`12/12`), drainage (`9/9`), and hardware (`5/5`) defects (`mean satisfaction = 3.91`).
- **Perceptions:** `94.0%` (`47/50`) report women/girls feel safer, `96.0%` (`48/50`) report improved cleanliness, `92.0%` (`46/50`) report reduced open defecation and fewer child illnesses (self-reported).

![Demographics](../outputs/figures/fig02_sample_demographics_and_areas.png)
![Ownership vs Usage](../outputs/figures/fig03_ownership_vs_usage.png)
![Infrastructure Barriers](../outputs/figures/fig04_infrastructure_barriers.png)

### 8.2 Bhanpur & Sankapura Solar Initiative (`SRC-03`, `n = 70` surveyed; `443` total houses)
- **Adoption Pipeline (`Table 1, p. 11`):** `105` houses installed (`95` Bhanpur = `28.4%`; `10` Sankapura = `25.0%` of `40` active), `200` awaiting (`180` Bhanpur, `20` Sankapura), `345` total interested (`92.5%` Bhanpur, `87.5%` active Sankapura), `30` declined (`25` Bhanpur, `5` Sankapura).
- **Financial & Environmental Projections (`Tables 2–3, pp. 11–13`):** Report projects monthly electricity bills falling `40–50%` from `₹1,000` to `₹500` (`₹6,000/yr` savings/HH; `4–6` yr ROI on `₹50,000` upfront contribution; `₹6,30,000/yr` across `105` installed HH). Estimated `CO2` savings are `1.2–1.5 tons/HH/yr` (`126–157.5 tons/yr` for `105` HH, `p. 12`), plus Sankapura's `10,000+` tree plantation (`50–75` / `75+ tons CO2/yr`, `pp. 7–8, 13`) and `1.5M liters/yr` thermal water savings (`p. 13`).
- **Energy Quality & Satisfaction (`Tables 4, 6, 8, pp. 14–17`):** Outage reliability improved (`42/70`, `60.0%`), fewer voltage fluctuations (`38/70`, `54.3%`), reduced night power issues (`35/70`, `50.0%`); `48/70` (`68.6%`, CI: `57.0%–78.2%`) supportive; installed satisfaction mean `4.32/5.00` (`n = 44`, `84.1%` rating 4 or 5).

![Solar Adoption and Satisfaction](../outputs/figures/fig09_solar_adoption_and_satisfaction.png)
![Solar Barriers and Financials](../outputs/figures/fig10_solar_barriers_and_financials.png)

---

## 9. Statistical Analysis (`T1`–`T15`)

All 15 hypothesis tests (Sanitation `T1–T13` in `outputs/tables/statistical_hypothesis_tests.csv`; Solar `T14–T15` in `outputs/tables/solar_statistical_tests.csv`) include explicit $H_0$/$H_1$, assumption checks, and effect sizes:
- **Sanitation Non-Use Drivers (`T3`, `T4`):** Drainage/septic issues (`p = 0.00005`, $V = 0.760$) and Poor toilet condition (`p = 0.00001`, $V = 0.901$) strongly distinguish the `5` intact ESI non-users from the `39` regular users. Dual-toilet ownership (`T1`: `p = 0.091`, $V = 0.323$) and household size (`T2`: `U = 55.0`, `p = 0.116`, $r = 0.436$) were non-significant under low power (`n = 5` non-users).
- **Enumerator Confounding Audit (`T6`, `T7`):** Pattern A (`"Daily"` / 5-disease list, `n = 29`) vs. Pattern B (`"Regular"` / `"Not knowing"`, `n = 16`) aligned **100%** ($V = 1.000$, `p < 0.00001`) with both maintenance attribution (`26/26` Female vs. `16/16` Household) and disease-reduction answers (`29/29` 5-disease list vs. `16/16` Unaware). Respondent gender (`T5`: `p = 0.228`) did not drive maintenance attribution.
- **Satisfaction Drivers (`T8`–`T13`):** Drainage/septic issues lowered satisfaction (`T9`: mean `3.11` vs. `4.58`, `U = 320.5`, `p = 0.00061`, $r = -0.656$), condition tiers differed significantly (`T10`: Kruskal–Wallis `H = 14.139`, `p = 0.00085`, $\varepsilon^2 = 0.258$), and composite defect count correlated negatively with satisfaction (`T11`: $\rho = -0.401$, `p = 0.00321`), whereas manual tank-filling (`T8`: `p = 0.966`), age (`T12`: `p = 0.643`), and household size (`T13`: `p = 0.107`) showed no significant association.
- **Solar Village Comparison (`T14`, `T15`):** Supportive attitude did not differ significantly between Bhanpur (`30/45`, `66.7%`) and Sankapura (`18/25`, `72.0%`; Fisher's `p = 0.790`, $V = 0.055$), nor did installation completion among interested households (`95/310` vs. `10/35`; Fisher's `p = 1.000`, $V = 0.014$).

![Gender and Enumerator Check](../outputs/figures/fig05_gender_maintenance_and_enumerator.png)
![Community Perceptions](../outputs/figures/fig06_community_perceptions_and_enumerator_check.png)
![Satisfaction Analysis](../outputs/figures/fig07_satisfaction_by_condition_and_issues.png)

---

## 10. Qualitative Findings

- **Sanitation Themes (`SRC-01`, `n = 29` substantive respondents out of `52`):** Water supply & taps (`22`, `75.9%` of substantive), terrace/tank leakage (`12`, `41.4%`), drainage/septic (`9`, `31.0%`), hardware/tiles/doors/lighting/demolished (`5`, `17.2%`), Western commode requests (`4`, `13.8%`), cleaning/bathroom (`3`, `10.3%`), complete absence of toilet (`1`, `3.4%`).
- **Solar Challenges & Suggestions (`SRC-03`, `n = 70`, `pp. 16–22`):** Fear of installation delays (`12`, `17.1%`; `24.3%` seek schedule updates), `₹50,000` upfront payment hesitation (`9`, `12.9%`; `24.3%` seek installments), terrace space/layout limits (`9`, `12.9%`), panel/meter authenticity doubts (`7`, `10.0%`; `21.4%` seek Adani certificates), political distrust & subsidy rumors (`9`, `12.9%`), and maintenance/helpline gaps (`15.7%` seek technical support; `32%` request training; `34%` know toll-free helpline).

![Qualitative Sanitation Themes](../outputs/figures/fig08_qualitative_improvement_themes.png)

---

## 11. Discussion

Across both ESI Sughad initiatives, high baseline community appreciation (`4.33/5` sanitation; `4.32/5` solar) coexists with concrete, concentrated operational bottlenecks. In Punadara sanitation, respondents tolerate manual tank-filling in satisfaction ratings (`p = 0.966`), yet **drainage/septic failures (`Tier 3`, `n = 5`)** cause complete discontinuation of ESI toilets—and 100% of those structural/drainage/leakage defects cluster in Khalavada. In Bhanpur and Sankapura solar, community interest is broad (`92.5%` Bhanpur; `87.5%` active Sankapura), yet the `200`-house backlog risks eroding trust unless shipment delays, upfront financing, and written Adani/net-meter authenticity documentation are addressed. Methodologically, the discrepancies uncovered between `SRC-01` and `SRC-02` and inside `SRC-03` highlight why NGOs should enforce raw-data archiving, unique IDs, and enumerator calibration alongside impact reporting.

---

## 12. Recommendations

| Area | Observed Finding | Interpretation | Evidence-Based Recommendation |
| --- | --- | --- | --- |
| **1. Water Supply** | `12/47` (`25.5%`) valid sanitation replies fill tanks manually (`SRC-01`; `40.0%` in `SRC-02` p.8); `22` request water/taps (`TH1`). | Manual hauling adds daily labour despite high satisfaction tolerance. | Prioritise piped main-line connections and inside taps in Khalavada (`16` mentions) and Behind School (`3` tap mentions). |
| **2. Sanitation Infrastructure** | `12/52` report terrace/tank leakage (`100%` in Khalavada); `5` report tiles/doors/lighting/demolished (`TH4`); `1` household (`PND-009`) has no toilet. | Localised construction/roofing defects degrade durability and privacy. | Execute Khalavada roof waterproofing and hardware retrofit package; verify `PND-009` and `PND-038` for construction/rehabilitation. |
| **3. Drainage** | `9/52` (`17.3%`) report drainage/septic issues (`100%` in Khalavada); all `5` intact ESI non-users report drainage problems (`p = 0.00005`). | Drainage/soak-pit failure is the single strongest correlate of toilet abandonment. | Conduct engineering audit of Khalavada soak-pit percolation and rehabilitate blocked drainage lines across the `5` unused units first. |
| **4. Sanitation Maintenance** | `61.4%` (`27/44`) valid replies cite women cleaners (`70.7%` in `SRC-02` p.7), though confounded by Pattern A/B (`V = 1.000`). | Maintenance expectations and cleaning responsibility need shared household norms. | Provide household maintenance kits and gender-inclusive hygiene sessions without assuming household division of labour. |
| **5. Accessibility** | `2` report elderly/knee-pain barriers, `1` partial accessibility (`SRC-01`), `4` request Western commodes (`18/150` in `SRC-02` p.11). | Squat-pan design restricts independent use by elderly/mobility-impaired adults. | Pilot raised commode chairs or Western-seat retrofits for elderly/pregnant household members. |
| **6. Solar System Maintenance** | `32%` request panel-cleaning/troubleshooting training; `34%` know toll-free helpline; service center is `45 km` away in Mehsana (`SRC-03`, p.22); `12` fear delays (`p.19`); `7` doubt panel/meter authenticity (`p.18`). | Trust and long-term uptime depend on local support and transparent documentation, not just installation volume. | Train local village solar technicians in Bhanpur/Sankapura, issue written Adani serial & meter authenticity certificates, publish clear queue timelines, and explore installment options for `₹50,000` contribution. |
| **7. Monitoring & Evaluation** | `98` claimed sanitation rows absent from `SRC-01`; `4` ASHA cols 100% blank; `V=1.000` enumerator collinearity; internal table conflicts in `SRC-02` & `SRC-03`; no `household_id`. | Unvalidated forms and unarchived datasets undermine impact credibility. | Mandate `household_id`, skip logic, separate ASHA forms, pre-field enumerator calibration, metered utility verification for solar savings, and versioned raw data archiving. |

---

## 13. Limitations

See [limitations.md](limitations.md) for the complete register (missing microdata for `SRC-02` remainder & `SRC-03`, internal PDF contradictions, small `n=52` power, observational self-reported design, enumerator `V=1.000` confounding, and absence of `household_id`).

---

## 14. Conclusion

ESI Sughad's sanitation and solar initiatives demonstrate substantial community goodwill (`88.6%` regular use among intact Punadara ESI owners; `4.32/5` installed solar satisfaction in Bhanpur/Sankapura). Converting physical coverage into durable rural impact now depends on targeted engineering fixes in Khalavada (drainage, leakage, piped water), transparent supply-chain/financing support in Bhanpur and Sankapura (delay communication, authenticity certificates, village solar technicians), and rigorous data-governance reforms so future assessments match raw household evidence without internal discrepancies.

---

## 15. References

1. Primary Survey Dataset (`SRC-01`): *Punadara Household Sanitation Survey Export* (`data/raw/raw_data.xlsx`, `n = 52`, collected December 3, 2025).
2. ESI Sughad & TTEC Foundation (`SRC-02`): *Comprehensive Impact Assessment Report: ESI Sughad & TTEC Foundation Sanitation Initiative, Punadara, Gujarat* (26 pp., December 20, 2025; cited pages: 1, 4–18, 21–26).
3. ESI Sughad DAU Intern Team (`SRC-03`): *Comprehensive Impact Assessment Report: ESI Sughad Solar Energy Initiative, Bhanpur & Sankapura Villages, Mehsana District, Gujarat* (35 pp., December 9, 2025; cited pages: 1–27, 35).
