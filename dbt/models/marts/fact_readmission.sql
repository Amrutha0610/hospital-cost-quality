-- One row per hospital and condition for the reporting period in the file.
select
    facility_id || '-' || measure_id as readmission_key,
    facility_id,
    measure_id,
    case measure_id
        when 'READM-30-AMI-HRRP' then 'Heart attack'
        when 'READM-30-CABG-HRRP' then 'Heart bypass surgery'
        when 'READM-30-COPD-HRRP' then 'COPD'
        when 'READM-30-HF-HRRP' then 'Heart failure'
        when 'READM-30-HIP-KNEE-HRRP' then 'Hip or knee replacement'
        when 'READM-30-PN-HRRP' then 'Pneumonia'
        else measure_id
    end as condition,
    period_start,
    period_end,
    discharges,
    excess_readmission_ratio,
    predicted_readmission_rate,
    expected_readmission_rate
from {{ ref('stg_readmissions') }}
