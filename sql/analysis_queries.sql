-- ============================================================================
-- ESI Sughad — Rural Development Impact Analytics
-- PostgreSQL Data Validation & Analytical Queries (sql/analysis_queries.sql)
-- ============================================================================
-- Demonstrates:
--   - Data validation queries against staging & clean tables
--   - SELECT / WHERE, GROUP BY / HAVING
--   - INNER & LEFT JOINs across dim_faliya, dim_initiative, and fact tables
--   - Subqueries & Common Table Expressions (CTEs)
--   - Window functions (SUM() OVER, RANK() OVER, PARTITION BY)
--   - Conditional aggregation (COUNT(*) FILTER (WHERE ...))
-- ============================================================================

SET search_path TO esi_sughad, public;

-- ============================================================================
-- PART A: DATA VALIDATION QUERIES
-- ============================================================================

-- V1. Staging vs. Clean Row Count & Numeric Domain Validation
SELECT
    (SELECT COUNT(*) FROM staging_sanitation_survey) AS staging_rows,
    (SELECT COUNT(*) FROM fact_sanitation_survey) AS clean_rows,
    COUNT(*) FILTER (WHERE age < 18 OR age > 100) AS out_of_range_age,
    COUNT(*) FILTER (WHERE household_size < 1 OR household_size > 25) AS out_of_range_hh,
    COUNT(*) FILTER (WHERE satisfaction_score NOT BETWEEN 1 AND 5) AS invalid_satisfaction
FROM fact_sanitation_survey;

-- V2. Separation of Valid, Not Applicable, and Ambiguous Statuses
SELECT
    COUNT(*) FILTER (WHERE usage_frequency_status IN ('Valid', 'Valid (Mapped from Reason)')) AS usage_valid,
    COUNT(*) FILTER (WHERE usage_frequency_status = 'Not Applicable') AS usage_not_applicable,
    COUNT(*) FILTER (WHERE usage_frequency_status IN ('Ambiguous', 'Inconsistent / Dual-Toilet')) AS usage_ambiguous_or_inconsistent,
    COUNT(*) FILTER (WHERE maintenance_role_status = 'Valid') AS maint_valid,
    COUNT(*) FILTER (WHERE maintenance_role_status = 'Ambiguous') AS maint_ambiguous
FROM fact_sanitation_survey;

-- ============================================================================
-- PART B: 18 ANALYTICAL QUERIES (SANITATION, SOLAR & CROSS-SOURCE)
-- ============================================================================

-- Q1. Sanitation Usage Frequency Distribution with Window Percentage Share
SELECT
    usage_frequency_clean,
    usage_frequency_status,
    COUNT(*) AS respondent_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_of_sample
FROM fact_sanitation_survey
GROUP BY usage_frequency_clean, usage_frequency_status
ORDER BY respondent_count DESC;

-- Q2. Toilet Access vs. Actual Regular Usage by Ownership Typology (Conditional Aggregation)
SELECT
    toilet_ownership_typology,
    COUNT(*) AS total_respondents,
    COUNT(*) FILTER (WHERE regular_use_binary IS TRUE) AS regular_users,
    COUNT(*) FILTER (WHERE regular_use_binary IS FALSE) AS non_regular_or_unused,
    COUNT(*) FILTER (WHERE regular_use_binary IS NULL) AS not_applicable,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE regular_use_binary IS TRUE)
        / NULLIF(COUNT(*) FILTER (WHERE regular_use_binary IS NOT NULL), 0),
        1
    ) AS regular_use_pct_applicable
FROM fact_sanitation_survey
GROUP BY toilet_ownership_typology
ORDER BY total_respondents DESC;

-- Q3. Water Supply Connection Mode vs. Regular Use & Satisfaction
SELECT
    water_connection_type,
    COUNT(*) AS respondents,
    COUNT(*) FILTER (WHERE regular_use_binary IS TRUE) AS regular_users,
    COUNT(*) FILTER (WHERE regular_use_binary IS FALSE) AS non_users,
    ROUND(AVG(satisfaction_score), 2) AS mean_satisfaction
FROM fact_sanitation_survey
WHERE water_supply_status <> 'Not Applicable'
GROUP BY water_connection_type
ORDER BY respondents DESC;

-- Q4. Toilet Physical Condition vs. Satisfaction Distribution (Mean & Median)
SELECT
    toilet_condition_clean,
    COUNT(*) AS respondents,
    ROUND(AVG(satisfaction_score), 2) AS mean_satisfaction,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY satisfaction_score) AS median_satisfaction
FROM fact_sanitation_survey
WHERE toilet_condition_status = 'Valid'
GROUP BY toilet_condition_clean
ORDER BY respondents DESC;

-- Q5. Infrastructure Gaps by Village Faliya (JOIN + HAVING + Window Rank)
WITH faliya_metrics AS (
    SELECT
        df.area_faliya_clean,
        COUNT(*) AS respondents,
        COUNT(*) FILTER (WHERE f.flag_water_tank_manual_or_needed) AS water_or_tap_issues,
        COUNT(*) FILTER (WHERE f.flag_leakage_issue) AS leakage_issues,
        COUNT(*) FILTER (WHERE f.flag_drainage_or_septic_issue) AS drainage_septic_issues,
        COUNT(*) FILTER (WHERE f.flag_structural_hardware_issue) AS hardware_issues,
        ROUND(AVG(f.infra_issue_count), 2) AS avg_defect_count,
        ROUND(AVG(f.satisfaction_score), 2) AS avg_satisfaction
    FROM fact_sanitation_survey f
    INNER JOIN dim_faliya df ON f.faliya_id = df.faliya_id
    GROUP BY df.area_faliya_clean
    HAVING COUNT(*) >= 2
)
SELECT
    *,
    RANK() OVER (ORDER BY avg_defect_count DESC, avg_satisfaction ASC) AS infrastructure_priority_rank
FROM faliya_metrics
ORDER BY respondents DESC;

-- Q6. Maintenance Responsibility by Respondent Gender & Enumerator Pattern (CTE)
WITH valid_maint AS (
    SELECT gender, enumerator_coding_pattern, maintenance_role_clean
    FROM fact_sanitation_survey
    WHERE maintenance_role_status = 'Valid'
)
SELECT
    enumerator_coding_pattern,
    gender,
    COUNT(*) AS valid_n,
    COUNT(*) FILTER (WHERE maintenance_role_clean = 'Female Household Members') AS female_attributed,
    COUNT(*) FILTER (WHERE maintenance_role_clean LIKE 'Household%') AS household_attributed,
    ROUND(100.0 * COUNT(*) FILTER (WHERE maintenance_role_clean = 'Female Household Members') / COUNT(*), 1) AS pct_female
FROM valid_maint
GROUP BY enumerator_coding_pattern, gender
ORDER BY enumerator_coding_pattern, gender;

-- Q7. Self-Reported Disease Reduction Stratified by Enumerator Coding Pattern
SELECT
    enumerator_coding_pattern,
    disease_reduction_clean,
    COUNT(*) AS respondents,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY enumerator_coding_pattern), 1) AS pct_within_pattern
FROM fact_sanitation_survey
GROUP BY enumerator_coding_pattern, disease_reduction_clean
ORDER BY enumerator_coding_pattern, respondents DESC;

-- Q8. Women's Safety Perceptions & Community Advocacy (Conditional Aggregation)
SELECT
    women_safety_clean,
    COUNT(*) AS respondents,
    COUNT(*) FILTER (WHERE encourage_neighbours_clean = 'Yes') AS encourages_neighbours,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_of_total
FROM fact_sanitation_survey
WHERE women_safety_status <> 'Not Applicable'
GROUP BY women_safety_clean
ORDER BY respondents DESC;

-- Q9. Household Size Bands & Usage Patterns (CTE)
WITH hh_bands AS (
    SELECT
        household_size,
        CASE
            WHEN household_size BETWEEN 1 AND 3 THEN '1-3 (Small)'
            WHEN household_size BETWEEN 4 AND 6 THEN '4-6 (Medium)'
            ELSE '7+ (Large)'
        END AS hh_size_band,
        regular_use_binary,
        satisfaction_score
    FROM fact_sanitation_survey
)
SELECT
    hh_size_band,
    COUNT(*) AS respondents,
    COUNT(*) FILTER (WHERE regular_use_binary IS TRUE) AS regular_users,
    COUNT(*) FILTER (WHERE regular_use_binary IS FALSE) AS non_users,
    ROUND(AVG(satisfaction_score), 2) AS mean_satisfaction
FROM hh_bands
GROUP BY hh_size_band
ORDER BY MIN(household_size);

-- Q10. Satisfaction Score Cumulative Distribution (Window Functions)
SELECT
    satisfaction_score,
    COUNT(*) AS respondents,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_share,
    SUM(COUNT(*)) OVER (ORDER BY satisfaction_score) AS cumulative_count,
    ROUND(100.0 * SUM(COUNT(*)) OVER (ORDER BY satisfaction_score) / SUM(COUNT(*)) OVER (), 1) AS cumulative_pct
FROM fact_sanitation_survey
GROUP BY satisfaction_score
ORDER BY satisfaction_score;

-- Q11. Infrastructure Defect Count (0-4) vs. Mean Satisfaction & Non-Use
SELECT
    infra_issue_count,
    COUNT(*) AS respondents,
    ROUND(AVG(satisfaction_score), 2) AS mean_satisfaction,
    COUNT(*) FILTER (WHERE regular_use_binary IS FALSE) AS non_regular_users
FROM fact_sanitation_survey
GROUP BY infra_issue_count
ORDER BY infra_issue_count;

-- Q12. Qualitative Sanitation Improvement Themes (JOIN + Subquery Denominator)
SELECT
    t.theme_code,
    t.theme_name,
    COUNT(*) AS respondent_mentions,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM fact_sanitation_survey), 1) AS pct_of_all_52,
    ROUND(
        100.0 * COUNT(*) / (SELECT COUNT(DISTINCT respondent_id) FROM fact_qualitative_themes),
        1
    ) AS pct_of_substantive
FROM fact_qualitative_themes t
GROUP BY t.theme_code, t.theme_name
ORDER BY respondent_mentions DESC;

-- Q13. Elderly/Accessibility Barriers & Western Toilet Requests
SELECT
    accessibility_clean,
    COUNT(*) AS respondents,
    COUNT(*) FILTER (WHERE flag_western_toilet_needed) AS western_commode_requests,
    ROUND(AVG(age), 1) AS mean_age
FROM fact_sanitation_survey
GROUP BY accessibility_clean
ORDER BY respondents DESC;

-- Q14. Cross-Column Logical Inconsistency Audit
SELECT
    respondent_id,
    area_faliya_clean,
    toilet_ownership_typology,
    usage_frequency_clean,
    satisfaction_score,
    consistency_flag
FROM fact_sanitation_survey
WHERE consistency_flag <> 'No Flag'
ORDER BY respondent_id;

-- Q15. Solar Initiative Adoption & Community Attitude by Village (JOIN dim_initiative)
SELECT
    di.initiative_name,
    s.domain,
    s.geography,
    s.metric,
    s.value,
    s.unit_or_denominator,
    s.pdf_page_ref
FROM fact_solar_report_metrics s
INNER JOIN dim_initiative di ON s.initiative_code = di.initiative_code
WHERE s.domain IN ('Adoption Status', 'Community Attitude (n=70)')
ORDER BY s.domain, s.geography, s.value DESC;

-- Q16. Solar Technical & Financial/Trust Barriers Ranked by Frequency
SELECT
    domain,
    metric,
    value AS affected_households,
    ROUND(100.0 * value / 70.0, 1) AS pct_of_surveyed_70,
    pdf_page_ref,
    RANK() OVER (ORDER BY value DESC) AS barrier_rank
FROM fact_solar_report_metrics
WHERE domain IN ('Technical Challenges (n=70)', 'Financial & Trust Barriers (n=70)')
ORDER BY affected_households DESC, metric;

-- Q17. Cross-Source Audit: Sanitation Primary Survey (SRC-01) vs. PDF Report (SRC-02)
SELECT
    r.domain,
    r.indicator,
    r.pdf_reported_value,
    r.pdf_page_ref,
    r.comparison_with_primary_n52
FROM fact_sanitation_report_metrics r
ORDER BY r.san_metric_id;

-- Q18. Integrated Sanitation Intervention Priority Queue (Tiers 1-5)
WITH tiered AS (
    SELECT
        respondent_id,
        area_faliya_clean,
        toilet_ownership_typology,
        toilet_condition_clean,
        infra_issue_count,
        satisfaction_score,
        CASE
            WHEN NOT has_any_functional_toilet THEN 'Tier 4: Unserved / Demolished'
            WHEN regular_use_binary IS FALSE THEN 'Tier 3: Present but Unused'
            WHEN infra_issue_count >= 2 OR toilet_condition_clean <> 'Good' THEN 'Tier 2: Active Use w/ Multi-Defects'
            WHEN infra_issue_count = 1 THEN 'Tier 1: Active Use w/ Single Barrier'
            ELSE 'Tier 0: Active Use & No Gaps'
        END AS usability_tier
    FROM fact_sanitation_survey
)
SELECT
    usability_tier,
    COUNT(*) AS households,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_of_sample,
    ROUND(AVG(satisfaction_score), 2) AS mean_satisfaction,
    STRING_AGG(respondent_id, ', ' ORDER BY respondent_id) AS respondent_ids
FROM tiered
GROUP BY usability_tier
ORDER BY usability_tier;
