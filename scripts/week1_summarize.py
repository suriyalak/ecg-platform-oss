"""สรุปข้อมูลเบื้องต้นของชุดข้อมูล PTB-XL จากไฟล์ ptbxl_database.csv"""

import ast
import csv
import json
import logging
from collections import Counter
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


def summarize(path: str | Path) -> dict:
    """อ่านไฟล์ CSV ของ PTB-XL และสรุปจำนวน record, ผู้ป่วยไม่ซ้ำ และรหัสวินิจฉัยเบื้องต้น

    Args:
        path: พาธไปยังไฟล์ ptbxl_database.csv

    Returns:
        dict ที่เก็บผลการสรุปข้อมูล
    """
    csv_path = Path(path)
    if not csv_path.exists():
        logger.error("ไม่พบไฟล์ข้อมูลที่: %s", csv_path)
        raise FileNotFoundError(f"ไม่พบไฟล์: {csv_path}")

    n_records = 0
    unique_patients: set[str] = set()
    scp_counter: Counter[str] = Counter()

    try:
        with csv_path.open(mode="r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                n_records += 1
                patient_id = row.get("patient_id", "").strip()
                if patient_id:
                    unique_patients.add(patient_id)

                raw_scp = row.get("scp_codes", "{}").strip()
                try:
                    scp_dict = ast.literal_eval(raw_scp)
                    if isinstance(scp_dict, dict):
                        scp_counter.update(scp_dict.keys())
                except (ValueError, SyntaxError) as exc:
                    logger.warning("แปลง scp_codes ไม่สำเร็จในแถวที่ %d: %s", n_records, exc)

    except OSError as exc:
        logger.error("เกิดข้อผิดพลาดระหว่างอ่านไฟล์: %s", exc)
        raise

    result = {
        "n_records": n_records,
        "n_patients": len(unique_patients),
        "top_5_scp_codes": dict(scp_counter.most_common(5)),
    }
    logger.info(
        "สรุปผลสำเร็จ: %d records / %d ผู้ป่วยไม่ซ้ำ",
        result["n_records"],
        result["n_patients"],
    )
    return result


if __name__ == "__main__":
    data_file = Path("data/ptbxl/ptbxl_database.csv")
    output_file = Path("notes/week1_counts.json")

    summary = summarize(data_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with output_file.open(mode="w", encoding="utf-8") as out_f:
        json.dump(summary, out_f, ensure_ascii=False, indent=2)

    logger.info("บันทึกผลลัพธ์ลง %s เรียบร้อยแล้ว", output_file)
