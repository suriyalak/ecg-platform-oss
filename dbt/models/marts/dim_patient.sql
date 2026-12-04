select
    patient_hash,
    min(recording_date) as first_record_date,
    max(recording_date) as last_record_date,
    count(*) as n_records,
    max(sex) as sex,
    max(age) as age_at_last_record
from {{ ref('stg_ecg_records') }}
group by patient_hash
