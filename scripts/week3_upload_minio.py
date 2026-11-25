"""LAB 3.3: อัปโหลดไฟล์ PTB-XL (records100 + metadata CSV) ขึ้น MinIO bucket ecg-raw"""

from concurrent.futures import ThreadPoolExecutor
import logging
import os
from pathlib import Path
import boto3

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger(__name__)


def upload_ptbxl(data_dir: str | Path = "data/ptbxl", bucket: str = "ecg-raw", workers: int = 8) -> int:
    s3 = boto3.client(
        "s3",
        endpoint_url=os.getenv("MINIO_ENDPOINT", "http://localhost:9000"),
        aws_access_key_id=os.getenv("MINIO_USER", "minio"),
        aws_secret_access_key=os.getenv("MINIO_PASSWORD", "minio12345"),
    )

    existing = [b["Name"] for b in s3.list_buckets().get("Buckets", [])]
    if bucket not in existing:
        s3.create_bucket(Bucket=bucket)
        log.info("สร้าง bucket %s เรียบร้อยแล้ว", bucket)

    root = Path(data_dir)
    files = sorted((root / "records100").rglob("*_lr.*")) + [
        root / "ptbxl_database.csv",
        root / "scp_statements.csv",
    ]
    log.info("กำลังอัปโหลดทั้งหมด %d ไฟล์ขึ้น s3://%s ...", len(files), bucket)

    def put(path: Path) -> None:
        s3.upload_file(str(path), bucket, path.relative_to(root).as_posix())

    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(put, files))

    log.info("อัปโหลดเสร็จสมบูรณ์: %d ไฟล์", len(files))
    return len(files)


if __name__ == "__main__":
    upload_ptbxl()
