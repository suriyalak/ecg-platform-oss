-- แปลง scp_codes (jsonb) เป็นตาราง label หนึ่งแถวต่อรหัส (เงื่อนไข diagnostic = 1 และ likelihood >= 50)
DROP TABLE IF EXISTS raw.ptbxl_labels;

CREATE TABLE raw.ptbxl_labels AS
SELECT
    m.ecg_id,
    m.patient_id,
    kv.code AS scp_code,
    s.diagnostic_class AS superclass,
    (kv.value)::numeric AS likelihood
FROM raw.ptbxl_metadata AS m
CROSS JOIN LATERAL jsonb_each_text(m.scp_codes) AS kv(code, value)
JOIN raw.scp_statements AS s ON s.scp_code = kv.code
WHERE s.diagnostic = 1
  AND (kv.value)::numeric >= 50
  AND s.diagnostic_class IS NOT NULL;

CREATE INDEX idx_ptbxl_labels_superclass ON raw.ptbxl_labels (superclass);
CREATE INDEX idx_ptbxl_labels_ecg_id ON raw.ptbxl_labels (ecg_id);
