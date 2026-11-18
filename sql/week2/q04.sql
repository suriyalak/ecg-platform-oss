-- ข้อ 4: สัดส่วน MI แยกตามเพศและช่วงอายุ (<50, 50-69, 70+)
WITH mi_records AS (
    SELECT DISTINCT ecg_id
    FROM raw.ptbxl_labels
    WHERE superclass = 'MI'
)
SELECT
    CASE m.sex
        WHEN 0 THEN 'Male (0)'
        WHEN 1 THEN 'Female (1)'
        ELSE 'Unknown'
    END AS sex_label,
    CASE
        WHEN m.age < 50 THEN '<50'
        WHEN m.age < 70 THEN '50-69'
        ELSE '70+'
    END AS age_band,
    COUNT(*) AS total_records,
    COUNT(mi.ecg_id) AS mi_records,
    ROUND(100.0 * AVG((mi.ecg_id IS NOT NULL)::int), 2) AS mi_pct
FROM raw.ptbxl_metadata AS m
LEFT JOIN mi_records AS mi ON mi.ecg_id = m.ecg_id
WHERE m.age IS NOT NULL
GROUP BY 1, 2
ORDER BY 1, 2;
