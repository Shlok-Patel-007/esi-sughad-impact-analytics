# ESI SUGHEAD — Rural Development Impact Analytics: DAX Measures Library

**Power BI Data Model Tables:**
1. `cleaned_data` (`data/processed/cleaned_data.csv`, `n = 52` Punadara sanitation survey records)
2. `qualitative_themes_bridge` (derived in Power Query from `outputs/tables/qualitative_coded_records.csv`, linked Many-to-One on `respondent_id`)
3. `pdf_solar_report_metrics` (`data/processed/pdf_solar_report_metrics.csv`, aggregate verified solar indicators from `SRC-03`)
4. `pdf_sanitation_report_metrics` (`data/processed/pdf_sanitation_report_metrics.csv`, aggregate benchmark table from `SRC-02`)

---

## 1. Sanitation Overview & Access Measures (`cleaned_data`)

```dax
Sanitation Responses =
COUNTROWS ( 'cleaned_data' )
```

```dax
ESI Toilet Assigned Count =
CALCULATE (
    COUNTROWS ( 'cleaned_data' ),
    LEFT ( 'cleaned_data'[esi_toilet_access_clean], 3 ) = "Yes"
)
```

```dax
ESI Access Rate % =
DIVIDE ( [ESI Toilet Assigned Count], [Sanitation Responses], 0 )
```

```dax
Intact ESI Facility Count =
CALCULATE (
    COUNTROWS ( 'cleaned_data' ),
    'cleaned_data'[has_intact_esi_toilet] = TRUE ()
)
```

```dax
Any Functional Toilet % =
DIVIDE (
    CALCULATE (
        COUNTROWS ( 'cleaned_data' ),
        'cleaned_data'[has_any_functional_toilet] = TRUE ()
    ),
    [Sanitation Responses],
    0
)
```

```dax
Regular Use Rate % (Intact ESI) =
DIVIDE (
    CALCULATE (
        COUNTROWS ( 'cleaned_data' ),
        'cleaned_data'[has_intact_esi_toilet] = TRUE (),
        'cleaned_data'[regular_use_binary] = TRUE ()
    ),
    [Intact ESI Facility Count],
    0
)
```

```dax
Sanitation Mean Satisfaction =
AVERAGE ( 'cleaned_data'[satisfaction_score] )
```

```dax
Sanitation Median Satisfaction =
MEDIAN ( 'cleaned_data'[satisfaction_score] )
```

```dax
Perceived Cleanliness Improved % (Applicable) =
VAR AppN =
    CALCULATE (
        COUNTROWS ( 'cleaned_data' ),
        'cleaned_data'[cleanliness_improved_status] <> "Not Applicable"
    )
VAR YesN =
    CALCULATE (
        COUNTROWS ( 'cleaned_data' ),
        LEFT ( 'cleaned_data'[cleanliness_improved_clean], 3 ) = "Yes"
    )
RETURN
    DIVIDE ( YesN, AppN, 0 )
```

```dax
Perceived Women Safety Improved % (Applicable) =
VAR AppN =
    CALCULATE (
        COUNTROWS ( 'cleaned_data' ),
        'cleaned_data'[women_safety_status] <> "Not Applicable"
    )
VAR YesN =
    CALCULATE (
        COUNTROWS ( 'cleaned_data' ),
        'cleaned_data'[women_safety_clean] = "Yes"
    )
RETURN
    DIVIDE ( YesN, AppN, 0 )
```

---

## 2. Sanitation Infrastructure & Qualitative Measures

```dax
Manual Water Tank Filling % (Valid Water) =
VAR ValidN =
    CALCULATE (
        COUNTROWS ( 'cleaned_data' ),
        'cleaned_data'[water_supply_status] = "Valid"
    )
VAR ManualN =
    CALCULATE (
        COUNTROWS ( 'cleaned_data' ),
        'cleaned_data'[water_connection_type] = "Manual Tank Filling"
    )
RETURN
    DIVIDE ( ManualN, ValidN, 0 )
```

```dax
Leakage Issue Count =
CALCULATE (
    COUNTROWS ( 'cleaned_data' ),
    'cleaned_data'[flag_leakage_issue] = TRUE ()
)
```

```dax
Drainage or Septic Issue Count =
CALCULATE (
    COUNTROWS ( 'cleaned_data' ),
    'cleaned_data'[flag_drainage_or_septic_issue] = TRUE ()
)
```

```dax
Hardware / Structural Issue Count =
CALCULATE (
    COUNTROWS ( 'cleaned_data' ),
    'cleaned_data'[flag_structural_hardware_issue] = TRUE ()
)
```

```dax
Western Commode Requested Count =
CALCULATE (
    COUNTROWS ( 'cleaned_data' ),
    'cleaned_data'[flag_western_toilet_needed] = TRUE ()
)
```

```dax
Sanitation Theme Mentions =
DISTINCTCOUNT ( 'qualitative_themes_bridge'[respondent_id] )
```

```dax
Sanitation Priority Households (Tiers 2-4) =
CALCULATE (
    COUNTROWS ( 'cleaned_data' ),
    'cleaned_data'[has_any_functional_toilet] = FALSE ()
        || 'cleaned_data'[regular_use_binary] = FALSE ()
        || 'cleaned_data'[infra_issue_count] >= 2
        || (
            'cleaned_data'[toilet_condition_status] = "Valid"
                && 'cleaned_data'[toilet_condition_clean] <> "Good"
        )
)
```

---

## 3. Solar Energy Aggregate Measures (`pdf_solar_report_metrics`)

*Note: All solar measures read strictly from the verified PDF aggregate table (`SRC-03`). No synthetic household-level rows are generated.*

```dax
Solar Houses Installed =
CALCULATE (
    SUM ( 'pdf_solar_report_metrics'[value] ),
    'pdf_solar_report_metrics'[domain] = "Adoption Status",
    'pdf_solar_report_metrics'[metric] = "Houses installed (completed)",
    'pdf_solar_report_metrics'[geography] IN { "Bhanpur", "Sankapura" }
)
```

```dax
Solar Houses Awaiting Pipeline =
CALCULATE (
    MAX ( 'pdf_solar_report_metrics'[value] ),
    'pdf_solar_report_metrics'[domain] = "Adoption Status",
    'pdf_solar_report_metrics'[metric] = "Awaiting installation (pipeline)",
    'pdf_solar_report_metrics'[geography] = "Combined"
)
```

```dax
Solar Projected Annual Savings (105 Installed, INR) =
CALCULATE (
    MAX ( 'pdf_solar_report_metrics'[value] ),
    'pdf_solar_report_metrics'[domain] = "Financial Impact",
    'pdf_solar_report_metrics'[metric] = "Extrapolated annual savings (installed)"
)
```

```dax
Solar Projected Annual Savings (345 Interested, INR) =
CALCULATE (
    MAX ( 'pdf_solar_report_metrics'[value] ),
    'pdf_solar_report_metrics'[domain] = "Financial Impact",
    'pdf_solar_report_metrics'[metric] = "Projected annual savings (interested)"
)
```

```dax
Solar Mean Satisfaction (n=44 Installed) =
CALCULATE (
    MAX ( 'pdf_solar_report_metrics'[value] ),
    'pdf_solar_report_metrics'[domain] = "Satisfaction (n=44 installed)",
    'pdf_solar_report_metrics'[metric] = "Mean satisfaction score (1-5)"
)
```

```dax
Solar Supportive Attitude % (n=70) =
VAR SupCount =
    CALCULATE (
        MAX ( 'pdf_solar_report_metrics'[value] ),
        'pdf_solar_report_metrics'[domain] = "Community Attitude (n=70)",
        'pdf_solar_report_metrics'[metric] = "Supportive toward solar initiative"
    )
RETURN
    DIVIDE ( SupCount, 70, 0 )
```

```dax
Solar Metric Value =
SUM ( 'pdf_solar_report_metrics'[value] )
```
