# Data Directory Governance & Privacy Policy

- `data/raw/` **(Protected — Gitignored):** Holds the original `raw_survey_responses.csv` and `raw_data.xlsx` containing respondent names and timestamps. Excluded via `.gitignore` so private/identifiable data is never pushed to GitHub. Confidential PDF reports are likewise excluded.
- `data/processed/` **(De-Identified & Publicly Shareable):**
  - `cleaned_data.csv` (`52` rows × `74` cols): Pseudonymised Punadara sanitation survey (`PND-001`–`PND-052`), `4` empty ASHA columns dropped, `Valid` / `Not Applicable` / `Ambiguous` statuses separated.
  - `staging_anonymised.csv`: De-identified staging table matching `sql/schema.sql` (`staging_sanitation_survey`).
  - `data_dictionary.csv` & `cleaning_log.csv`: Full metadata and `98` documented cleaning rules.
  - `pdf_sanitation_report_metrics.csv` (`28` rows) & `pdf_solar_report_metrics.csv` (`46` rows): Structured, non-PII aggregate metrics extracted with exact page references from `SRC-02` and `SRC-03`.
