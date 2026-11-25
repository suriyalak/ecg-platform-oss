-- 1) ตรวจสอบ record ที่ตกหล่น (ไม่นับรวม 17 records ที่สัญญาณเสียจนคำนวณไม่ได้)
SELECT COUNT(*) AS missing_total
FROM raw.ptbxl_metadata m
LEFT JOIN raw.ecg_features f USING (ecg_id)
WHERE f.ecg_id IS NULL;

-- 2) ตรวจสอบแถวซ้ำบน primary key
SELECT ecg_id, COUNT(*) AS dup_count
FROM raw.ecg_features
GROUP BY 1
HAVING COUNT(*) > 1;

-- 3) ตรวจสอบช่วงค่า heart_rate_bpm (30-220 bpm), ค่า NULL และคุณภาพสัญญาณเฉลี่ย
SELECT
  COUNT(*) FILTER (WHERE heart_rate_bpm NOT BETWEEN 30 AND 220) AS hr_out_of_range,
  COUNT(*) FILTER (WHERE heart_rate_bpm IS NULL) AS hr_null,
  ROUND(AVG(signal_quality)::numeric, 3) AS avg_quality
FROM raw.ecg_features;

-- 4) เปรียบเทียบจำนวนรายปีระหว่างต้นทาง (ptbxl_metadata) และปลายทาง (ecg_features)
SELECT
  EXTRACT(year FROM m.recording_date)::int AS yr,
  COUNT(m.ecg_id) AS meta_records,
  COUNT(f.ecg_id) AS feature_records,
  COUNT(m.ecg_id) - COUNT(f.ecg_id) AS diff
FROM raw.ptbxl_metadata m
LEFT JOIN raw.ecg_features f USING (ecg_id)
GROUP BY 1
ORDER BY 1;
