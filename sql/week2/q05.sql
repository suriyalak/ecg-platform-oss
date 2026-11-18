-- ข้อ 5: record ที่มีมากกว่า 1 superclass มีกี่ record และคู่ที่พบบ่อยที่สุดคือคู่ไหน
WITH distinct_sc AS (
    SELECT DISTINCT ecg_id, superclass
    FROM raw.ptbxl_labels
),
multi_records AS (
    SELECT ecg_id
    FROM distinct_sc
    GROUP BY ecg_id
    HAVING COUNT(*) > 1
),
pairs AS (
    SELECT
        a.superclass AS superclass_1,
        b.superclass AS superclass_2,
        COUNT(*) AS pair_count
    FROM distinct_sc AS a
    JOIN distinct_sc AS b
      ON a.ecg_id = b.ecg_id
     AND a.superclass < b.superclass
    GROUP BY 1, 2
)
SELECT
    (SELECT COUNT(*) FROM multi_records) AS total_multi_superclass_records,
    superclass_1,
    superclass_2,
    pair_count
FROM pairs
ORDER BY pair_count DESC;
