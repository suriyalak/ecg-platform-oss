"""สกัด ECG features จากไฟล์ WFDB (ใช้ร่วมกันระหว่างสคริปต์และ Docker loader)"""
from pathlib import Path
import neurokit2 as nk
import numpy as np
import wfdb

EMPTY = dict(heart_rate_bpm=None, rr_std_ms=None, qrs_ms=None)


def qrs_width_ms(clean_sig: np.ndarray, info: dict, fs: int) -> float | None:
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
