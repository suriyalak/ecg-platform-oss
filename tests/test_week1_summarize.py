from pathlib import Path
from scripts.week1_summarize import summarize


def test_summarize_sample_csv(tmp_path: Path) -> None:
    sample_csv = tmp_path / "sample.csv"
    sample_csv.write_text(
        'ecg_id,patient_id,scp_codes\n'
        '1,101,"{\'NORM\': 100.0, \'SR\': 0.0}"\n'
        '2,101,"{\'NORM\': 80.0}"\n'
        '3,102,"{\'IMI\': 50.0, \'SR\': 0.0}"\n',
        encoding="utf-8",
    )

    res = summarize(sample_csv)
    assert res["n_records"] == 3
    assert res["n_patients"] == 2
    assert res["top_5_scp_codes"]["NORM"] == 2
