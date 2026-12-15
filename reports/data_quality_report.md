# Data Quality & Validation Report

**Dataset:** `data/processed/cleaned_data.csv` (`n = 52` respondents, `74` columns including clean variables, validity statuses, defect flags, and preserved raw non-PII responses)
**Raw Source Preserved:** `data/raw/raw_data.xlsx` & `data/raw/raw_survey_responses.csv`

---

## 1. Automated Validation Suite Results

| Validation Check | Status | Details |
| --- | --- | --- |
| Record Count Preservation | PASS | Cleaned=52, Raw=52 (expected 52) |
| PII Removal Verification | PASS | Forbidden columns=[], leaked full names=[] |
| Numeric Domain Bounds | PASS | Age [21..80], HH Size [1..12], Satisfaction [1..5] |
| Primary Key Uniqueness (respondent_id) | PASS | Unique IDs=52/52 |
| Standardised Categorical Completeness | PASS | 0 unexpected nulls |

---

## 2. Separation of Valid, Ambiguous, and Not-Applicable Responses

Rather than treating placeholder text (`Not there`, `Drainage problem`, `Demolished`, `Yes` in a `Who` field) as substantive category answers or imputing them as negative, every analytical column is paired with a status column:

| Analytical Variable | Valid | Valid (Caveated / Unaware) | Not Applicable | Ambiguous / Inconsistent |
| --- | ---: | ---: | ---: | ---: |
| Usage Frequency | 48 | 0 | 3 | 1 |
| Before-Toilet Practice | 51 | 0 | 0 | 1 |
| Accessibility | 47 | 0 | 2 | 3 |
| Water Supply | 47 | 0 | 2 | 3 |
| Toilet Condition | 50 | 0 | 2 | 0 |
| Maintenance Role | 44 | 0 | 2 | 6 |
| Women's Safety | 47 | 0 | 2 | 3 |
| Cleanliness Perception | 47 | 2 | 2 | 1 |
| Disease Reduction Perception | 30 | 21 | 1 | 0 |
| Children's Health Perception | 47 | 0 | 2 | 3 |
| Pregnant/Elderly Difficulty Reduction | 47 | 0 | 2 | 3 |
| Open Defecation Change | 46 | 0 | 2 | 4 |
| Toilet Preference | 48 | 1 | 1 | 2 |
| Encourage Neighbours | 49 | 0 | 1 | 2 |

---

## 3. Ownership Typology Breakdown (`n = 52`)

| Ownership Typology | Count | % of Sample |
| --- | ---: | ---: |
| ESI Toilet Only | 39 | 75.0% |
| Personal / Non-ESI Toilet Only | 6 | 11.5% |
| ESI + Personal Toilet | 5 | 9.6% |
| No Toilet Facility | 1 | 1.9% |
| ESI Toilet Demolished | 1 | 1.9% |

---

## 4. Cross-Column Logical Inconsistencies Flagged (`11` records)

| Respondent ID | Ownership Typology | Usage Frequency | Satisfaction | Consistency Flag |
| --- | --- | --- | ---: | --- |
| PND-005 | Personal / Non-ESI Toilet Only | Daily | 4 | No ESI toilet; ratings/usage refer to personal toilet |
| PND-007 | ESI + Personal Toilet | Not Used | 4 | Non-use yet high satisfaction (>=4) |
| PND-010 | Personal / Non-ESI Toilet Only | Daily | 4 | No ESI toilet; ratings/usage refer to personal toilet |
| PND-011 | ESI Toilet Only | Regular | 5 | Stopped open defecation yet prefers outside |
| PND-024 | ESI Toilet Only | Not Used | 4 | Non-use yet high satisfaction (>=4) |
| PND-036 | Personal / Non-ESI Toilet Only | Regular | 5 | No ESI toilet; ratings/usage refer to personal toilet |
| PND-038 | ESI Toilet Demolished | Not Applicable (Demolished) | 3 | Demolished facility yet neutral satisfaction (3) |
| PND-045 | ESI + Personal Toilet | Not Used (ESI) / Regular (Own) | 2 | Zero ESI users yet 'Regular' frequency (uses personal toilet) |
| PND-048 | Personal / Non-ESI Toilet Only | Regular | 3 | No ESI toilet; ratings/usage refer to personal toilet |
| PND-050 | Personal / Non-ESI Toilet Only | Daily | 5 | No ESI toilet; ratings/usage refer to personal toilet |
| PND-052 | Personal / Non-ESI Toilet Only | Not Applicable (No ESI Toilet; Has Own) | 4 | No ESI toilet; ratings/usage refer to personal toilet |

---

## 5. Enumerator Coding Pattern Note

| Enumerator Coding Pattern | Count | % of Sample |
| --- | ---: | ---: |
| Pattern A ('Daily' / 5-Disease List) | 29 | 55.8% |
| Pattern B ('Regular' / 'Not knowing') | 16 | 30.8% |
| Pattern C (Non-Use / Sentinel / Other) | 7 | 13.5% |
