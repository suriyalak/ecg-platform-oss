-- ข้อ 2: สัดส่วนเพศและอายุเฉลี่ย (จัดการอายุ 300 ซึ่งหมายถึงมากกว่า 89 ปี ด้วย NULLIF)
SELECT
    CASE sex
        WHEN 0 THEN 'Male (0)'
        WHEN 1 THEN 'Female (1)'
        ELSE 'Unknown'
    END AS sex_label,
    COUNT(*) AS n_records,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_records,
    ROUND(AVG(NULLIF(age, 300)), 2) AS avg_age_excl_300,
    COUNT(*) FILTER (WHERE age = 300) AS count_age_300
FROM raw.ptbxl_metadata
GROUP BY sex
ORDER BY sex;
