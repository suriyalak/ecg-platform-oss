-- ข้อ 8: แต่ละ strat_fold มีกี่ record และมีผู้ป่วยซ้ำข้าม fold หรือไม่
WITH fold_summary AS (
    SELECT
        strat_fold,
        COUNT(*) AS n_records,
        COUNT(DISTINCT patient_id) AS n_patients
    FROM raw.ptbxl_metadata
    GROUP BY strat_fold
),
cross_fold_patients AS (
    SELECT patient_id
    FROM raw.ptbxl_metadata
    GROUP BY patient_id
    HAVING COUNT(DISTINCT strat_fold) > 1
)
SELECT
    f.strat_fold,
    f.n_records,
    f.n_patients,
    (SELECT COUNT(*) FROM cross_fold_patients) AS patients_across_multiple_folds
FROM fold_summary AS f
ORDER BY f.strat_fold;
