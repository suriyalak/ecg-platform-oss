-- ข้อ 10: อายุเฉลี่ยของผู้ป่วย MI เทียบกับ NORM ต่างกันกี่ปี (ตัดค่า age = 300 ออก)
WITH record_groups AS (
    SELECT
        m.ecg_id,
        NULLIF(m.age, 300) AS clean_age,
        BOOL_OR(l.superclass = 'MI') AS has_mi,
        BOOL_OR(l.superclass = 'NORM') AS has_norm
    FROM raw.ptbxl_metadata AS m
    LEFT JOIN raw.ptbxl_labels AS l ON l.ecg_id = m.ecg_id
    GROUP BY m.ecg_id, m.age
)
SELECT
    ROUND(AVG(clean_age) FILTER (WHERE has_mi), 2) AS avg_age_mi,
    ROUND(AVG(clean_age) FILTER (WHERE has_norm), 2) AS avg_age_norm,
    ROUND(
        AVG(clean_age) FILTER (WHERE has_mi) - AVG(clean_age) FILTER (WHERE has_norm),
        2
    ) AS age_diff_years
FROM record_groups;
