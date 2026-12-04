with m as (
    select * from {{ source('raw', 'ptbxl_metadata') }}
),
f as (
    select * from {{ source('raw', 'ecg_features') }}
)
select
    m.ecg_id,
    m.patient_id,
    md5('scai-salt-' || m.patient_id::text) as patient_hash,
    case when m.age >= 300 then null else m.age end as age,
    case m.sex when 0 then 'M' when 1 then 'F' end as sex,
    m.recording_date::date as recording_date,
    m.strat_fold,
    f.heart_rate_bpm,
    f.rr_std_ms,
    f.qrs_ms,
    f.signal_quality
from m
left join f using (ecg_id)
