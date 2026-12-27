select
    lpad(trim(rndrng_prvdr_ccn), 6, '0') as facility_id,
    trim(rndrng_prvdr_org_name) as facility_name,
    trim(rndrng_prvdr_city) as city,
    trim(rndrng_prvdr_state_abrvtn) as state,
    lpad(trim(rndrng_prvdr_zip5), 5, '0') as zip_code,
    lpad(trim(drg_cd), 3, '0') as drg_code,
    trim(drg_desc) as drg_description,
    year::int as year,
    {{ to_number('tot_dschrgs') }} as discharges,
    {{ to_number('avg_submtd_cvrd_chrg') }} as avg_submitted_charge,
    {{ to_number('avg_tot_pymt_amt') }} as avg_total_payment,
    {{ to_number('avg_mdcr_pymt_amt') }} as avg_medicare_payment
from {{ source('cms', 'inpatient') }}
