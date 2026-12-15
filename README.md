# ESI Sughad — Rural Development Impact Analytics (`esi-sughad-impact-analytics`)

A reproducible, applied data analytics and public-health/rural-energy research project evaluating two ESI Sughad initiatives in Gujarat, India:
1. **Sanitation Initiative (Punadara, Gujarat):** Primary household survey (`n = 52`) audited alongside the 26-page ESI Sughad & TTEC Foundation Impact Assessment PDF (`n = 150` → `505`).
2. **Rooftop Solar Energy & Plantation Initiative (Bhanpur & Sankapura, Mehsana, Gujarat):** 35-page Impact Assessment PDF (`n = 70` surveyed; `105` installed, `200` pipeline).

Built strictly with conventional, reproducible analytics (`Python`, `PostgreSQL`, `Power BI`) — zero black-box ML or agent orchestration.

---

## Key Analytical Highlights
- **Access vs. Sustained Use (Punadara, `SRC-01`):** `86.5%` (`45/52`) assigned an ESI toilet (`44` intact, `1` demolished); `88.6%` (`39/44`) of intact ESI owners report daily/regular use, while `5` (`11.4%`) do not use the ESI facility.
- **Physical Failure Concentration:** `100%` (`5/5`) of intact ESI non-users report drainage/septic issues (Fisher's exact `p = 0.00005`, $V = 0.760$) and Poor condition (`p = 0.00001`, $V = 0.901$). **Khalavada (`n = 22`)** holds `12/12` (`100%`) leakage reports, `9/9` (`100%`) drainage reports, and `5/5` (`100%`) hardware defects.
- **Methodological & Cross-Source Audit:** Uncovered `98` missing rows between `SRC-01` (`n=52`) and `SRC-02` (`n=150`), internal PDF table/cost contradictions (`SRC-02` pp. 5 vs. 14; `SRC-03` pp. 9–10, 16), and `100%` enumerator-pattern collinearity (`V = 1.000`) on maintenance and disease items.
- **Solar Energy Findings (`SRC-03`):** `105` completed installations (`95` Bhanpur, `10` Sankapura), `68.6%` (`48/70`) supportive attitude, `4.32/5.00` installed satisfaction (`n = 44`), projected `₹6,000/yr` household bill savings, and key bottlenecks around installation delays (`17.1%`) and `₹50,000` upfront cost (`12.9%`).

---

## Repository Structure

```text
esi-sughad-impact-analytics/
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── raw/                  # Protected raw survey files (gitignored)
│   ├── processed/            # De-identified CSVs & extracted PDF benchmarks
│   └── README.md
├── notebooks/
│   ├── 01_data_audit.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_exploratory_analysis.ipynb
│   ├── 04_statistical_analysis.ipynb
│   └── 05_qualitative_analysis.ipynb
├── src/
│   ├── data_loader.py
│   ├── cleaning.py
│   ├── validation.py
│   ├── analysis.py
│   └── visualisation.py
├── sql/
│   ├── schema.sql
│   └── analysis_queries.sql
├── dashboard/
│   ├── dax_measures.md
│   └── dashboard_design.md
├── reports/
│   ├── research_report.md
│   ├── findings.md
│   ├── limitations.md
│   ├── source_inventory.md
│   └── data_quality_report.md
└── outputs/
    ├── figures/              # 11 publication-grade PNG figures
    └── tables/               # Audited CSV tables across both initiatives
```

---

## Execution Instructions

```bash
pip install -r requirements.txt
python src/data_loader.py
python src/cleaning.py
python src/validation.py
python src/analysis.py
```

For PostgreSQL (`14+`), run [sql/schema.sql](sql/schema.sql) followed by [sql/analysis_queries.sql](sql/analysis_queries.sql) (contains validation checks + 18 analytical queries). For Power BI Desktop (**ESI SUGHEAD — Rural Development Impact Analytics**), follow [dashboard/dashboard_design.md](dashboard/dashboard_design.md) and [dashboard/dax_measures.md](dashboard/dax_measures.md).

---

## Ethics & Privacy
No respondent names, exact timestamps, or confidential raw PDFs are committed to public tracking. All survey records in `data/processed/` are pseudonymised (`PND-001`–`PND-052`).
