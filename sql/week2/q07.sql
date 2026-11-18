-- ข้อ 7: จำนวน record ต่อปีที่บันทึก (1989-1996) และปีไหนมากที่สุด
SELECT
    EXTRACT(YEAR FROM recording_date)::int AS yr,
    COUNT(*) AS n_records
FROM raw.ptbxl_metadata
WHERE EXTRACT(YEAR FROM recording_date) BETWEEN 1989 AND 1996
GROUP BY 1
ORDER BY n_records DESC;
