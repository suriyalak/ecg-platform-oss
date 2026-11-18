-- Runs once when the postgres volume is first created.
-- Warehouse layers used throughout the program.
CREATE SCHEMA IF NOT EXISTS raw;       -- loaded as-is from PTB-XL files / Kafka
CREATE SCHEMA IF NOT EXISTS staging;   -- cleaned, typed (dbt)
CREATE SCHEMA IF NOT EXISTS marts;     -- analytics tables the agent reads (dbt)
CREATE SCHEMA IF NOT EXISTS ml;        -- training stats, model versions, predictions
CREATE SCHEMA IF NOT EXISTS stream;    -- real-time heart-rate windows

-- Separate databases for the tools that need their own metadata store.
CREATE DATABASE airflow;
CREATE DATABASE metabase;

-- Read-only role for the AI agent (guardrail: it can never write).
CREATE ROLE agent_ro LOGIN PASSWORD 'agent_ro';
GRANT CONNECT ON DATABASE ecg TO agent_ro;
GRANT USAGE ON SCHEMA marts, stream TO agent_ro;
ALTER DEFAULT PRIVILEGES IN SCHEMA marts GRANT SELECT ON TABLES TO agent_ro;
ALTER DEFAULT PRIVILEGES IN SCHEMA stream GRANT SELECT ON TABLES TO agent_ro;

-- Raw PTB-XL metadata (loaded in week 2 with COPY or pandas.to_sql)
CREATE TABLE IF NOT EXISTS raw.ptbxl_metadata (
  ecg_id          INTEGER PRIMARY KEY,
  patient_id      INTEGER NOT NULL,
  age             NUMERIC,
  sex             SMALLINT,            -- 0 = male, 1 = female (PTB-XL convention)
  height          NUMERIC,
  weight          NUMERIC,
  recording_date  TIMESTAMP,
  scp_codes       JSONB,               -- {"NORM": 100.0, ...}
  strat_fold      SMALLINT,
  filename_lr     TEXT,
  filename_hr     TEXT
);

-- Features computed in week 3–4 (Mini Project 1)
CREATE TABLE IF NOT EXISTS raw.ecg_features (
  ecg_id          INTEGER PRIMARY KEY REFERENCES raw.ptbxl_metadata(ecg_id),
  patient_id      INTEGER NOT NULL,
  recording_date  DATE,
  heart_rate_bpm  DOUBLE PRECISION,
  rr_std_ms       DOUBLE PRECISION,
  qrs_ms          DOUBLE PRECISION,
  signal_quality  DOUBLE PRECISION,
  computed_at     TIMESTAMPTZ DEFAULT now()
);
CREATE INDEX IF NOT EXISTS ecg_features_patient_idx ON raw.ecg_features (patient_id);
CREATE INDEX IF NOT EXISTS ecg_features_date_idx    ON raw.ecg_features (recording_date);

-- Streaming windows written by the Kafka consumer (week 7)
CREATE TABLE IF NOT EXISTS stream.hr_windows (
  window_start    TIMESTAMPTZ NOT NULL,
  device_id       TEXT NOT NULL,
  patient_hash    TEXT NOT NULL,        -- hashed, never the raw patient_id
  avg_hr          DOUBLE PRECISION,
  n_samples       INTEGER,
  PRIMARY KEY (window_start, device_id)
);

-- Training statistics the MLOps drift check compares against (week 11 → 14)
CREATE TABLE IF NOT EXISTS ml.training_stats (
  model_version   TEXT NOT NULL,
  feature         TEXT NOT NULL,
  mean            DOUBLE PRECISION,
  sd              DOUBLE PRECISION,
  trained_at      TIMESTAMPTZ DEFAULT now(),
  PRIMARY KEY (model_version, feature)
);
