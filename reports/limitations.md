# Limitations & Methodological Caveats

1. **Missing Raw Household Microdata for `SRC-02` Remainder & All of `SRC-03`:** Only `52` of the `150` claimed Punadara sanitation interviews were available in raw tabular form (`SRC-01`), and `0` household-level records were available for the Bhanpur/Sankapura solar survey (`SRC-03`). No synthetic microdata was generated to fill these gaps.
2. **Internal Report Contradictions (Not Silently Reconciled):**
   - `SRC-02` Table 1 (`p. 5`) vs. Appendix A.1 (`p. 14`) disagree on area sample counts (`Vachli Fadi` `32` vs `38`; `Other Areas` `0` vs `18`).
   - `SRC-02` Table 14 (`p. 16`) codes `"Not knowing"` from `SRC-01` as `"No"` under Health Improvement.
   - `SRC-03` Cost table (`p. 9–10`) lists `₹95,000` system cost alongside `₹78,000` subsidy + `₹50,000` household contribution (`= ₹1,28,000`), and calls `₹50,000` `"47.4%"` (`50k/95k = 52.6%`).
   - `SRC-03` Abstract (`p. 1`) cites `"65% supportive"`, while Table 6 (`p. 16`) computes `48/70 = 68.6%`.
   - `SRC-03` Visit tables (`p. 3–4` vs. `p. 24`) list different daily interview totals per visit day (`20+25+15+10` vs. `30+15+25`).
3. **Small Sample Size & Low Power (`SRC-01`, `n = 52`):** Subgroups such as intact ESI non-users (`n = 5`) and dual owners (`n = 5`) limit statistical power; non-significant p-values (`p >= 0.05`) do not prove absence of effect, and multivariable regression/ML were withheld due to $\text{EPV} < 10$.
4. **Observational Cross-Sectional Data & Self-Report Bias:** Neither sanitation nor solar surveys provide clinically verified health metrics or metered utility-bill audit logs; no causal claims can be made.
5. **Enumerator Confounding (`SRC-01`):** `100%` collinearity (`V = 1.000`, `p < 0.00001`) between two enumerator phrasing patterns and both maintenance-role (`Female` vs `Household`) and disease-reduction (`5-disease list` vs `Not knowing`) responses prevents separating interviewer habits from village-area variation.
6. **Absence of `household_id` & Off-Schema Entries (`SRC-01`):** Respondents cannot be guaranteed to represent independent households, and `5` rows used repeated sentinel strings (`"Drainage problem"`, `"Not there"`, `"Not in use"`, `"Demolished"`).
7. **Non-Generalisability:** Findings apply strictly to the surveyed respondents/reports in Punadara, Bhanpur, and Sankapura during December 2025.
