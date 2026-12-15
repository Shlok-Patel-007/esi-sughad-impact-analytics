-- ============================================================================
-- ESI Sughad — Rural Development Impact Analytics
-- PostgreSQL Relational Schema & Validation Checks (sql/schema.sql)
-- ============================================================================
-- Covers:
--   1. Sanitation household survey staging & clean analytical tables (Punadara)
--   2. Qualitative theme bridge table (Punadara open-ended responses)
--   3. Solar initiative aggregate benchmark table (Bhanpur & Sankapura, SRC-03)
--   4. Sanitation PDF benchmark table (SRC-02) for cross-source SQL auditing
--
-- Privacy Note:
--   Respondent names and exact HH:MM:SS timestamps are excluded; records use
--   pseudonymous `respondent_id` (`PND-001`..`PND-052`), `survey_date`, and
--   `interview_order`.
-- ============================================================================

CREATE SCHEMA IF NOT EXISTS esi_sughad;
SET search_path TO esi_sughad, public;

-- ----------------------------------------------------------------------------
-- 1. Staging Table: De-Identified Raw Sanitation Survey Responses
-- ----------------------------------------------------------------------------
DROP TABLE IF EXISTS staging_sanitation_survey CASCADE;
CREATE TABLE staging_sanitation_survey (
    respondent_id                   VARCHAR(10) PRIMARY KEY,
    survey_date                     DATE NOT NULL,
    interview_order                 SMALLINT NOT NULL CHECK (interview_order > 0),
    age_raw                         TEXT,
    gender_raw                      TEXT,
    occupation_raw                  TEXT,
    household_size_raw              TEXT,
    area_faliya_raw                 TEXT,
    esi_toilet_access_raw           TEXT,
    users_count_raw                 TEXT,
    usage_frequency_raw             TEXT,
    non_use_reason_raw              TEXT,
    accessibility_raw               TEXT,
    before_defecation_raw           TEXT,
    cleanliness_improved_raw        TEXT,
    disease_reduction_raw           TEXT,
    children_less_sick_raw          TEXT,
    pregnant_elderly_diff_raw       TEXT,
    water_supply_raw                TEXT,
    maintenance_role_raw            TEXT,
    toilet_condition_raw            TEXT,
    women_safety_raw                TEXT,
    open_defecation_change_raw      TEXT,
    toilet_preference_raw           TEXT,
    encourage_neighbours_raw        TEXT,
    improvements_needed_raw         TEXT,
    satisfaction_score_raw          TEXT,
    additional_comments_raw         TEXT
);

-- ----------------------------------------------------------------------------
-- 2. Dimension Table: Initiatives & Geographies
-- ----------------------------------------------------------------------------
DROP TABLE IF EXISTS dim_faliya CASCADE;
CREATE TABLE dim_faliya (
    faliya_id                       SERIAL PRIMARY KEY,
    area_faliya_clean               VARCHAR(60) NOT NULL UNIQUE
);

DROP TABLE IF EXISTS dim_initiative CASCADE;
CREATE TABLE dim_initiative (
    initiative_code                 VARCHAR(20) PRIMARY KEY,
    initiative_name                 VARCHAR(120) NOT NULL,
    partner_name                    VARCHAR(100) NOT NULL,
    geography                       VARCHAR(120) NOT NULL,
    source_id                       VARCHAR(15) NOT NULL
);

INSERT INTO dim_initiative (initiative_code, initiative_name, partner_name, geography, source_id) VALUES
    ('SAN-PND-SURVEY', 'Punadara Household Sanitation Survey', 'ESI Sughad (Treat Solutions)', 'Punadara, Gujarat', 'SRC-01'),
    ('SAN-PND-PDF',    'Punadara Sanitation Impact Assessment Report', 'ESI Sughad & TTEC Foundation', 'Punadara, Gujarat', 'SRC-02'),
    ('SOL-BHN-SNK',    'Solar Rooftop Energy & Plantation Initiative', 'ESI Sughad & Adani Solar', 'Bhanpur & Sankapura, Mehsana', 'SRC-03');

-- ----------------------------------------------------------------------------
-- 3. Clean Analytical Fact Table: Sanitation Household Survey (`cleaned_data.csv`)
-- ----------------------------------------------------------------------------
DROP TABLE IF EXISTS fact_sanitation_survey CASCADE;
CREATE TABLE fact_sanitation_survey (
    respondent_id                   VARCHAR(10) PRIMARY KEY,
    initiative_code                 VARCHAR(20) NOT NULL DEFAULT 'SAN-PND-SURVEY' REFERENCES dim_initiative(initiative_code),
    survey_date                     DATE NOT NULL,
    interview_order                 SMALLINT NOT NULL UNIQUE CHECK (interview_order BETWEEN 1 AND 500),
    faliya_id                       INTEGER NOT NULL REFERENCES dim_faliya(faliya_id),
    area_faliya_clean               VARCHAR(60) NOT NULL,

    age                             SMALLINT NOT NULL CHECK (age BETWEEN 18 AND 110),
    gender                          VARCHAR(16) NOT NULL CHECK (gender IN ('Male', 'Female', 'Other')),
    occupation_clean                VARCHAR(50) NOT NULL,
    occupation_group                VARCHAR(50) NOT NULL,
    household_size                  SMALLINT NOT NULL CHECK (household_size BETWEEN 1 AND 30),

    esi_toilet_access_clean         VARCHAR(40) NOT NULL,
    toilet_ownership_typology       VARCHAR(50) NOT NULL,
    has_intact_esi_toilet           BOOLEAN NOT NULL,
    has_any_functional_toilet       BOOLEAN NOT NULL,
    users_coverage_clean            VARCHAR(40) NOT NULL,
    usage_frequency_clean           VARCHAR(60) NOT NULL,
    usage_frequency_status          VARCHAR(40) NOT NULL,
    regular_use_binary              BOOLEAN,
    before_defecation_clean         VARCHAR(50) NOT NULL,
    before_defecation_status        VARCHAR(30) NOT NULL,

    accessibility_clean             VARCHAR(50) NOT NULL,
    accessibility_status            VARCHAR(30) NOT NULL,
    water_supply_clean              VARCHAR(60) NOT NULL,
    water_connection_type           VARCHAR(50) NOT NULL,
    water_supply_status             VARCHAR(30) NOT NULL,
    toilet_condition_clean          VARCHAR(50) NOT NULL,
    toilet_condition_status         VARCHAR(30) NOT NULL,

    maintenance_role_clean          VARCHAR(60) NOT NULL,
    maintenance_role_status         VARCHAR(30) NOT NULL,
    women_safety_clean              VARCHAR(50) NOT NULL,
    women_safety_status             VARCHAR(30) NOT NULL,

    cleanliness_improved_clean      VARCHAR(50) NOT NULL,
    cleanliness_improved_status     VARCHAR(30) NOT NULL,
    disease_reduction_clean         VARCHAR(60) NOT NULL,
    disease_reduction_status        VARCHAR(30) NOT NULL,
    children_less_sick_clean        VARCHAR(50) NOT NULL,
    children_less_sick_status       VARCHAR(30) NOT NULL,
    pregnant_elderly_reduced_diff_clean  VARCHAR(50) NOT NULL,
    pregnant_elderly_reduced_diff_status VARCHAR(30) NOT NULL,
    open_defecation_reduced_clean   VARCHAR(50) NOT NULL,
    open_defecation_reduced_status  VARCHAR(30) NOT NULL,
    toilet_preference_clean         VARCHAR(50) NOT NULL,
    toilet_preference_status        VARCHAR(30) NOT NULL,
    encourage_neighbours_clean      VARCHAR(50) NOT NULL,
    encourage_neighbours_status     VARCHAR(30) NOT NULL,

    satisfaction_score              SMALLINT NOT NULL CHECK (satisfaction_score BETWEEN 1 AND 5),
    flag_water_tank_manual_or_needed BOOLEAN NOT NULL,
    flag_drainage_or_septic_issue   BOOLEAN NOT NULL,
    flag_leakage_issue              BOOLEAN NOT NULL,
    flag_structural_hardware_issue  BOOLEAN NOT NULL,
    flag_western_toilet_needed      BOOLEAN NOT NULL,
    infra_issue_count               SMALLINT NOT NULL CHECK (infra_issue_count BETWEEN 0 AND 4),

    enumerator_coding_pattern       VARCHAR(60) NOT NULL,
    consistency_flag                TEXT NOT NULL,
    improvements_needed_raw         TEXT,
    additional_comments_raw         TEXT,
    non_use_reason_raw              TEXT
);

-- ----------------------------------------------------------------------------
-- 4. Bridge Table: Qualitative Improvement Themes (Sanitation)
-- ----------------------------------------------------------------------------
DROP TABLE IF EXISTS fact_qualitative_themes CASCADE;
CREATE TABLE fact_qualitative_themes (
    respondent_id                   VARCHAR(10) NOT NULL REFERENCES fact_sanitation_survey(respondent_id) ON DELETE CASCADE,
    theme_code                      VARCHAR(10) NOT NULL,
    theme_name                      VARCHAR(80) NOT NULL,
    PRIMARY KEY (respondent_id, theme_code)
);

-- ----------------------------------------------------------------------------
-- 5. Aggregate Benchmark Tables for PDF Extractions (SRC-02 & SRC-03)
-- ----------------------------------------------------------------------------
DROP TABLE IF EXISTS fact_solar_report_metrics CASCADE;
CREATE TABLE fact_solar_report_metrics (
    solar_metric_id                 SERIAL PRIMARY KEY,
    initiative_code                 VARCHAR(20) NOT NULL DEFAULT 'SOL-BHN-SNK' REFERENCES dim_initiative(initiative_code),
    domain                          VARCHAR(60) NOT NULL,
    geography                       VARCHAR(60) NOT NULL,
    metric                          VARCHAR(140) NOT NULL,
    value                           NUMERIC(14,2) NOT NULL,
    unit_or_denominator             VARCHAR(80) NOT NULL,
    pdf_page_ref                    VARCHAR(40) NOT NULL,
    notes_or_discrepancy            TEXT
);

DROP TABLE IF EXISTS fact_sanitation_report_metrics CASCADE;
CREATE TABLE fact_sanitation_report_metrics (
    san_metric_id                   SERIAL PRIMARY KEY,
    initiative_code                 VARCHAR(20) NOT NULL DEFAULT 'SAN-PND-PDF' REFERENCES dim_initiative(initiative_code),
    domain                          VARCHAR(60) NOT NULL,
    indicator                       VARCHAR(140) NOT NULL,
    pdf_reported_value              VARCHAR(80) NOT NULL,
    pdf_page_ref                    VARCHAR(40) NOT NULL,
    extrapolation_or_notes          TEXT,
    comparison_with_primary_n52     TEXT
);

CREATE INDEX idx_san_faliya ON fact_sanitation_survey(area_faliya_clean);
CREATE INDEX idx_san_typology ON fact_sanitation_survey(toilet_ownership_typology);
CREATE INDEX idx_solar_domain ON fact_solar_report_metrics(domain, geography);
