"""LAB 3.1: ตอบคำถามข้อ 1-5 ของสัปดาห์ที่ 2 ซ้ำด้วย pandas และตรวจสอบความตรงกันกับ SQL"""

from itertools import combinations
import pandas as pd
from sqlalchemy import create_engine

PG_DSN = "postgresql+psycopg://ecg:ecg@localhost:5432/ecg"


def run_lab31() -> dict:
    engine = create_engine(PG_DSN)
    meta = pd.read_sql("SELECT * FROM raw.ptbxl_metadata", engine)
    labels = pd.read_sql("SELECT * FROM raw.ptbxl_labels", engine)

    # ข้อ 1: จำนวน record, ผู้ป่วยทั้งหมด และผู้ป่วยที่มี > 1 record
    total_records = len(meta)
    total_patients = meta["patient_id"].nunique()
    repeat_patients = int((meta.groupby("patient_id").size() > 1).sum())

    # ข้อ 2: สัดส่วนเพศและอายุเฉลี่ย (จัดการอายุ 300 -> NaN)
    meta["clean_age"] = meta["age"].replace(300, pd.NA).astype("Float64")
    sex_summary = (
        meta.groupby("sex")
        .agg(
            n_records=("ecg_id", "count"),
            avg_age=("clean_age", "mean"),
        )
        .assign(pct=lambda d: (d["n_records"] / len(meta) * 100).round(2))
    )

    # ข้อ 3: จำนวน record ต่อ superclass และร้อยละของทั้งหมด
    sc_unique = labels[["ecg_id", "superclass"]].drop_duplicates()
    sc_counts = sc_unique.groupby("superclass").size().sort_values(ascending=False)
    sc_pct = (sc_counts / len(meta) * 100).round(2)

    # ข้อ 4: สัดส่วน MI แยกตามเพศและช่วงอายุ (<50, 50-69, 70+)
    mi_ids = set(labels.loc[labels["superclass"] == "MI", "ecg_id"])
    df4 = meta.dropna(subset=["age"]).copy()
    df4["has_mi"] = df4["ecg_id"].isin(mi_ids)
    df4["age_band"] = pd.cut(
        df4["age"],
        bins=[-1, 49.9, 69.9, 1000],
        labels=["<50", "50-69", "70+"],
    )
    mi_by_group = (
        df4.groupby(["sex", "age_band"], observed=False)["has_mi"]
        .agg(total="count", mi_records="sum", mi_pct=lambda s: round(s.mean() * 100, 2))
    )

    # ข้อ 5: record ที่มี > 1 superclass และคู่ที่พบบ่อยที่สุด
    sc_per_ecg = sc_unique.groupby("ecg_id")["superclass"].apply(lambda s: sorted(s.tolist()))
    multi_sc = sc_per_ecg[sc_per_ecg.str.len() > 1]
    pair_counts = (
        multi_sc.apply(lambda lst: list(combinations(lst, 2)))
        .explode()
        .value_counts()
    )

    print("=== Q1 ===")
    print(f"records={total_records}, patients={total_patients}, repeat={repeat_patients}")
    print("\n=== Q2 ===")
    print(sex_summary.round(2))
    print("\n=== Q3 ===")
    print(pd.DataFrame({"n_records": sc_counts, "pct": sc_pct}))
    print("\n=== Q4 ===")
    print(mi_by_group)
    print("\n=== Q5 ===")
    print(f"multi_superclass_records={len(multi_sc)}, top_pair={pair_counts.index[0]} ({pair_counts.iloc[0]})")

    return {
        "q1": (total_records, total_patients, repeat_patients),
        "q5_multi": len(multi_sc),
        "q5_top_pair": (pair_counts.index[0], int(pair_counts.iloc[0])),
    }


if __name__ == "__main__":
    run_lab31()
