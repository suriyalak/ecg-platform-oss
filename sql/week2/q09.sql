-- ข้อ 9: 10 รหัส SCP ที่พบบ่อยที่สุดพร้อมคำอธิบาย
SELECT
    kv.key AS scp_code,
    s.description,
    COUNT(*) AS n_records
FROM raw.ptbxl_metadata AS m
CROSS JOIN LATERAL jsonb_each_text(m.scp_codes) AS kv
LEFT JOIN raw.scp_statements AS s ON s.scp_code = kv.key
GROUP BY 1, 2
ORDER BY n_records DESC
LIMIT 10;
