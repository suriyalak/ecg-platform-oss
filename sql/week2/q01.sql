-- ข้อ 1: จำนวน record และผู้ป่วยทั้งหมด และผู้ป่วยที่มีมากกว่า 1 record มีกี่คน
WITH patient_counts AS (
    SELECT patient_id, COUNT(*) AS n_records
    FROM raw.ptbxl_metadata
    GROUP BY patient_id
)
SELECT
    (SELECT COUNT(*) FROM raw.ptbxl_metadata) AS total_records,
    COUNT(*) AS total_patients,
    COUNT(*) FILTER (WHERE n_records > 1) AS repeat_patients
FROM patient_counts;
