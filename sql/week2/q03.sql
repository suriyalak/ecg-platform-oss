-- ข้อ 3: จำนวน record ต่อ superclass และร้อยละของทั้งหมด (21,799 records)
SELECT
    superclass,
    COUNT(DISTINCT ecg_id) AS n_records,
    ROUND(
        100.0 * COUNT(DISTINCT ecg_id) / (SELECT COUNT(*) FROM raw.ptbxl_metadata),
        2
    ) AS pct_of_all_records
FROM raw.ptbxl_labels
GROUP BY superclass
ORDER BY n_records DESC;
