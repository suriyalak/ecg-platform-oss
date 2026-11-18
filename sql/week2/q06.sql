-- ข้อ 6: ผู้ป่วยที่เคย NORM แล้ว record ถัดมาเป็น MI มีกี่คน
WITH ordered_ecgs AS (
    SELECT
        m.patient_id,
        m.ecg_id,
        m.recording_date,
        BOOL_OR(l.superclass = 'NORM') AS is_norm,
        BOOL_OR(l.superclass = 'MI') AS is_mi
    FROM raw.ptbxl_metadata AS m
    LEFT JOIN raw.ptbxl_labels AS l ON l.ecg_id = m.ecg_id
    GROUP BY m.patient_id, m.ecg_id, m.recording_date
),
transitions AS (
    SELECT
        patient_id,
        is_mi,
        LAG(is_norm) OVER (
            PARTITION BY patient_id
            ORDER BY recording_date, ecg_id
        ) AS prev_was_norm
    FROM ordered_ecgs
)
SELECT COUNT(DISTINCT patient_id) AS patients_norm_to_mi
FROM transitions
WHERE prev_was_norm IS TRUE
  AND is_mi IS TRUE;
