# Week 5 — Data Modeling & ELT with dbt Core

## 1. Warehouse Architecture & Model Responsibilities
- **`raw` (`ptbxl_metadata`, `ptbxl_labels`, `ecg_features`)**: Source-of-truth tables populated by Python loaders. Contains raw `patient_id` and is restricted from BI/Agent roles.
- **`staging` (Views — `stg_ecg_records`, `stg_ecg_labels`)**:
  - `stg_ecg_records`: Casts data types (`recording_date::date`), normalizes sentinel values (`age >= 300 -> NULL`, `sex 0/1 -> M/F`), joins waveform features, and computes salted MD5 `patient_hash`.
  - `stg_ecg_labels`: Aggregates multi-label rows per `ecg_id` into boolean superclass flags (`is_norm`, `has_mi`, `has_sttc`, `has_cd`, `has_hyp`) via `bool_or()`, preventing row multiplication.
- **`marts` (Tables — `dim_patient`, `mart_patient_risk`)**:
  - `dim_patient` (18,869 rows): Patient-level summary keyed by `patient_hash` (`first_record_date`, `last_record_date`, `n_records`, `sex`, `age_at_last_record`).
  - `mart_patient_risk` (21,799 rows): De-identified analytics & AI Agent data contract combining ECG features, diagnostic flags, and `age_band` (`<50`, `50-69`, `70+`) with zero raw `patient_id` columns.
## 2. `dbt test` Results
- **Total Tests:** 17 (`PASS=16, WARN=1, ERROR=0`)
- **Warning Explanation (`dbt_utils.accepted_range` on `heart_rate_bpm` [30–220 bpm]):** Configured with `severity: warn`; returned `11` rows due to noisy ECG recordings producing false R-peak intervals (matching Week 4 reconciliation findings).

## 3. Role-Based Access Control Verification (`agent_ro`)
1. **Allowed query on `marts.mart_patient_risk`:**
```sql
SELECT age_band, COUNT(*) AS n, ROUND(100*AVG(has_mi::int),1) AS mi_pct
FROM marts.mart_patient_risk
GROUP BY 1 ORDER BY 1;
Result:
- <50: n = 5309, mi_pct = 6.4
- 50-69: n = 9689, mi_pct = 20.4
- 70+: n = 6801, mi_pct = 26.7
1. Blocked query on raw.ptbxl_metadata:
SELECT * FROM raw.ptbxl_metadata LIMIT 1;
Result: ERROR: permission denied for schema raw
4. Lineage Graph
- Screenshot saved at notes/images/week5_lineage.png (raw.* -> stg_ecg_records / stg_ecg_labels -> dim_patient / mart_patient_risk).
