# PTB-XL Batch ECG Feature Loader (Mini Project 1)

Dockerized multiprocessing batch pipeline that reads raw WFDB signals (`.hea` / `.dat`) from MinIO (`s3://ecg-raw`), extracts ECG features using `wfdb` and `neurokit2`, and performs idempotent upserts into PostgreSQL (`raw.ecg_features`).

## Architecture
`MinIO (s3://ecg-raw)` -> `loader container (multiprocessing.Pool)` -> `PostgreSQL (raw.ecg_features)`

- **Idempotency:** Uses `INSERT INTO raw.ecg_features ... ON CONFLICT (ecg_id) DO UPDATE` committed in batches of 500 rows. Re-running the job updates existing rows without creating duplicates.
- **Fault Tolerance & Fail-Fast:** Per-record exceptions (e.g., flat leads or unparseable R-peaks) are logged as warnings and skipped; if total failures exceed **2%**, the job exits with a non-zero status (`SystemExit`).

## Environment Variables
Configured via `.env` and `docker-compose.yml`:
- `PG_DSN`: PostgreSQL connection URI (default inside compose: `postgresql://ecg:ecg@postgres:5432/ecg`)
- `S3_ENDPOINT`: MinIO endpoint (default inside compose: `http://minio:9000`)
- `MINIO_USER` / `MINIO_PASSWORD`: MinIO credentials
- `WORKERS`: Number of worker processes (default: `6`)

## How to Run
```bash
# 1. Start core infrastructure (PostgreSQL + MinIO)
docker compose --profile core up -d

# 2. Build the loader image
docker compose --profile core build loader

# 3. Smoke test with 500 records (~33s)
docker compose --profile core run --rm loader 500

# 4. Run full batch load (21,799 records, ~20 min)
docker compose --profile core run --rm loader

# 5. Verify idempotency (re-run 100 records; row count stays identical)
docker compose --profile core run --rm loader 100

# 6. Run reconciliation checks
psql postgresql://ecg:ecg@localhost:5432/ecg -f sql/mp1/reconcile.sql
## Known Limitations
1. Very noisy or flat ECG recordings (~0.08% of PTB-XL) fail R-peak detection in neurokit2 and are skipped with a warning rather than inserted.
2. qrs_ms returns NULL when DWT wave delineation cannot reliably detect QRS onset/offset on low-quality signals.
