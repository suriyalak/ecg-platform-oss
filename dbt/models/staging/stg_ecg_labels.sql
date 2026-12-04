select
    ecg_id,
    bool_or(superclass = 'NORM') as is_norm,
    bool_or(superclass = 'MI') as has_mi,
    bool_or(superclass = 'STTC') as has_sttc,
    bool_or(superclass = 'CD') as has_cd,
    bool_or(superclass = 'HYP') as has_hyp
from {{ source('raw', 'ptbxl_labels') }}
group by ecg_id
