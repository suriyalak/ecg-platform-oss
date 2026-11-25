"""LAB 3.4: สกัด ECG features จากไฟล์ WFDB (ออกแบบให้ไม่ล้มทั้งชุดเมื่อ record เดียวเสีย)"""

import logging
from pathlib import Path
import sys
import neurokit2 as nk
import numpy as np
import pandas as pd
import wfdb

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger(__name__)

EMPTY = dict(heart_rate_bpm=None, rr_std_ms=None, qrs_ms=None)


def qrs_width_ms(clean_sig: np.ndarray, info: dict, fs: int) -> float | None:
    """คำนวณความกว้าง QRS (ms) จาก median(offset - onset) หากคำนวณไม่ได้คืน None"""
    try:
        _, waves = nk.ecg_delineate(clean_sig, info, sampling_rate=fs, method="dwt")
        onsets = np.array(waves.get("ECG_QRS_Onsets", []), dtype=float)
        offsets = np.array(waves.get("ECG_QRS_Offsets", []), dtype=float)
        valid = ~np.isnan(onsets) & ~np.isnan(offsets)
        if not np.any(valid):
            return None
        widths = (offsets[valid] - onsets[valid]) / fs * 1000.0
        widths = widths[widths > 0]
        return float(np.median(widths)) if len(widths) > 0 else None
    except Exception:
        return None


def features_for(path: str | Path) -> dict:
    """สกัด features จาก 1 record ให้คอลัมน์ตรงกับตาราง raw.ecg_features"""
    rec = wfdb.rdrecord(str(path))
    fs = rec.fs
    lead = rec.p_signal[:, rec.sig_name.index("II")]

    if np.ptp(lead) < 0.05:
        return {**EMPTY, "signal_quality": 0.0}

    clean = nk.ecg_clean(lead, sampling_rate=fs)
    _, info = nk.ecg_peaks(clean, sampling_rate=fs)
    r = info["ECG_R_Peaks"]

    if len(r) < 3:
        return {**EMPTY, "signal_quality": 0.1}

    rr = np.diff(r) / fs * 1000.0
    qrs = qrs_width_ms(clean, info, fs)
    quality = float(np.nanmean(nk.ecg_quality(clean, sampling_rate=fs)))

    return dict(
        heart_rate_bpm=float(60_000.0 / rr.mean()),
        rr_std_ms=float(rr.std()),
        qrs_ms=qrs,
        signal_quality=quality,
    )


def main() -> None:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    meta = pd.read_csv("data/ptbxl/ptbxl_database.csv", index_col="ecg_id").head(n)
    rows = []
    failed = 0

    for ecg_id, m in meta.iterrows():
        try:
            feats = features_for(f"data/ptbxl/{m.filename_lr}")
        except Exception as e:
            failed += 1
            log.warning("ecg_id %s failed: %s", ecg_id, e)
            continue

        rows.append({
            "ecg_id": int(ecg_id),
            "patient_id": int(m.patient_id),
            "recording_date": str(m.recording_date)[:10],
            **feats,
        })

    out_path = Path("data/features_sample.csv")
    pd.DataFrame(rows).to_csv(out_path, index=False)
    log.info("done %d/%d (failed=%d) -> %s", len(rows), n, failed, out_path)


if __name__ == "__main__":
    main()
