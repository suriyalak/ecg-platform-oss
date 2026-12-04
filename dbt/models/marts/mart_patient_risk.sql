select
    r.ecg_id,
    r.patient_hash,
    r.age,
    r.sex,
    r.recording_date,
    r.strat_fold,
    r.heart_rate_bpm,
    r.rr_std_ms,
    r.qrs_ms,
    r.signal_quality,
    coalesce(l.has_mi, false) as has_mi,
    coalesce(l.is_norm, false) as is_norm,
    coalesce(l.has_sttc, false) as has_sttc,
    coalesce(l.has_cd, false) as has_cd,
    coalesce(l.has_hyp, false) as has_hyp,
    case
        when r.age < 50 then '<50'
        when r.age < 70 then '50-69'
        else '70+'
    end as age_band
from {{ ref('stg_ecg_records') }} r
left join {{ ref('stg_ecg_labels') }} l using (ecg_id)
