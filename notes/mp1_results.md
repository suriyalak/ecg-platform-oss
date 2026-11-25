# Mini Project 1 Results — PTB-XL Batch Loader

## 1. Execution Summary
- **Command:** `docker compose --profile core run --rm loader`
- **Workers:** 6 (`multiprocessing.Pool`, memory limit 2 GB)
- **Total Metadata Records:** 21,799
- **Committed (`ok`):** 21,782 (99.92%)
- **Failed (`failed`):** 17 (0.078% — well below the 2% fail-fast threshold)
- **Elapsed Time:** 1,221.2s (~20.4 minutes, ~17.8 records/sec)
- **Idempotency Verification:** Re-running `loader 100` completed in 7.1s (`ok=100, failed=0`); `SELECT COUNT(*) FROM raw.ecg_features` remained `21782`.

## 2. Reconciliation Results (`sql/mp1/reconcile.sql`)
- **Missing vs `raw.ptbxl_metadata`:** `17` records (100% accounted for by the 17 failed records logged during ingestion)
- **Duplicate `ecg_id` rows:** `0`
- **Heart Rate Range (30–220 bpm):**
  - `hr_out_of_range`: `11` records (noisy ECGs producing false R-peak intervals)
  - `hr_null`: `55` records (flat leads with `ptp < 0.05` mV or `< 3` detected R-peaks)
  - `avg_quality`: `0.616`
- **Yearly Distribution (1984–2001):** Matches `raw.ptbxl_metadata` across all 18 years with total difference = `17`.

## 3. Root Cause of Failed Records (17 records)
- Severe baseline noise or corrupted signal segments caused `neurokit2` R-peak detection to return `NaN` indices (`cannot convert float NaN to integer`), which were caught per-record, logged as warnings, and skipped without aborting the batch.
