"""โหลดข้อมูล metadata (ptbxl_database.csv) และรหัสวินิจฉัย (scp_statements.csv) เข้า PostgreSQL schema raw"""

import ast
import json
import logging
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.dialects.postgresql import JSONB

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

PG_DSN = "postgresql+psycopg://ecg:ecg@localhost:5432/ecg"


def load_metadata(data_dir: str | Path = "data/ptbxl", dsn: str = PG_DSN) -> None:
    """โหลด ptbxl_database.csv และ scp_statements.csv เข้าสู่ PostgreSQL"""
    base_dir = Path(data_dir)
    db_csv = base_dir / "ptbxl_database.csv"
    scp_csv = base_dir / "scp_statements.csv"

    engine = create_engine(dsn)

    # 1. โหลด ptbxl_database.csv -> raw.ptbxl_metadata
    logger.info("กำลังอ่านไฟล์ %s ...", db_csv)
    df = pd.read_csv(db_csv, index_col="ecg_id")

    # แปลงชนิดข้อมูลให้ตรงกับ schema ใน PostgreSQL (timestamp และ jsonb)
    df["recording_date"] = pd.to_datetime(df["recording_date"])
    df["scp_codes"] = df["scp_codes"].apply(ast.literal_eval)

    cols = [
        "patient_id",
        "age",
        "sex",
        "height",
        "weight",
        "recording_date",
        "scp_codes",
        "strat_fold",
        "filename_lr",
        "filename_hr",
    ]

    with engine.begin() as conn:
        conn.execute(text("TRUNCATE raw.ptbxl_metadata CASCADE"))

    df[cols].to_sql(
        "ptbxl_metadata",
        engine,
        schema="raw",
        if_exists="append",
        index=True,
        index_label="ecg_id",
        chunksize=2000,
        dtype={"scp_codes": JSONB},
    )
    logger.info("โหลด raw.ptbxl_metadata สำเร็จ (%d แถว)", len(df))

    # 2. โหลด scp_statements.csv -> raw.scp_statements
    logger.info("กำลังอ่านไฟล์ %s ...", scp_csv)
    scp_df = pd.read_csv(scp_csv, index_col=0)
    scp_df.index.name = "scp_code"

    scp_df.to_sql(
        "scp_statements",
        engine,
        schema="raw",
        if_exists="replace",
        index=True,
        index_label="scp_code",
    )
    logger.info("โหลด raw.scp_statements สำเร็จ (%d แถว)", len(scp_df))


if __name__ == "__main__":
    load_metadata()
