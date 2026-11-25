"""Batch loader: ดึงไฟล์ ECG จาก MinIO -> สกัด features -> upsert ลง PostgreSQL"""

import logging
from multiprocessing import Pool
import os
import sys
import tempfile
import time
import boto3
import psycopg
from psycopg.rows import dict_row
from features import features_for

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger(__name__)

PG = os.getenv("PG_DSN", "postgresql://ecg:ecg@localhost:5432/ecg")
S3 = dict(
    endpoint_url=os.getenv("S3_ENDPOINT", "http://localhost:9000"),
    aws_access_key_id=os.getenv("MINIO_USER", "minio"),
    aws_secret_access_key=os.getenv("MINIO_PASSWORD", "minio12345"),
)

UPSERT = """
INSERT INTO raw.ecg_features
  (ecg_id, patient_id, recording_date, heart_rate_bpm, rr_std_ms, qrs_ms, signal_quality, computed_at)
VALUES (%(ecg_id)s, %(patient_id)s, %(recording_date)s, %(heart_rate_bpm)s,
        %(rr_std_ms)s, %(qrs_ms)s, %(signal_quality)s, now())
ON CONFLICT (ecg_id) DO UPDATE SET
  heart_rate_bpm = EXCLUDED.heart_rate_bpm, rr_std_ms = EXCLUDED.rr_std_ms,
  qrs_ms = EXCLUDED.qrs_ms, signal_quality = EXCLUDED.signal_quality, computed_at = now();
"""

_s3_client = None


def _init_worker() -> None:
    global _s3_client
    _s3_client = boto3.client("s3", **S3)


def process(row: dict) -> dict | None:
    s3 = _s3_client or boto3.client("s3", **S3)
    with tempfile.TemporaryDirectory() as d:
        base = os.path.basename(row["filename_lr"])
        try:
            for ext in (".hea", ".dat"):
                s3.download_file("ecg-raw", row["filename_lr"] + ext, f"{d}/{base}{ext}")
            f = features_for(f"{d}/{base}")
        except Exception as e:
            log.warning("ecg_id %s failed: %s", row["ecg_id"], e)
            return None
    rd = row["recording_date"]
    rd = rd.date() if hasattr(rd, "date") else rd
    return {"ecg_id": row["ecg_id"], "patient_id": row["patient_id"], "recording_date": rd, **f}


def main(limit: int | None = None, workers: int = 6) -> None:
    t0 = time.time()
    q = "SELECT ecg_id, patient_id, recording_date, filename_lr FROM raw.ptbxl_metadata ORDER BY ecg_id"
    with psycopg.connect(PG, row_factory=dict_row) as conn:
        rows = conn.execute(q + (f" LIMIT {limit}" if limit else "")).fetchall()
    log.info("Starting batch load: total=%d workers=%d", len(rows), workers)
    ok = fail = 0
    batch = []
    with Pool(workers, initializer=_init_worker) as pool, psycopg.connect(PG) as conn:
        for res in pool.imap_unordered(process, rows, chunksize=20):
            if res is None:
                fail += 1
                continue
            batch.append(res)
            if len(batch) >= 500:
                conn.cursor().executemany(UPSERT, batch)
                conn.commit()
                ok += len(batch)
                batch = []
                log.info("Progress: %d/%d committed (failed=%d)", ok, len(rows), fail)
        if batch:
            conn.cursor().executemany(UPSERT, batch)
            conn.commit()
            ok += len(batch)
    log.info("DONE ok=%d failed=%d elapsed=%.1fs", ok, fail, time.time() - t0)
    if fail > len(rows) * 0.02:
        raise SystemExit("more than 2% failed")


if __name__ == "__main__":
    lim = int(sys.argv[1]) if len(sys.argv) > 1 else None
    wrk = int(os.getenv("WORKERS", "6"))
    main(limit=lim, workers=wrk)
