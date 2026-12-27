select
    lpad(trim(facility_id), 6, '0') as facility_id,
    initcap(trim(facility_name)) as facility_name,
    trim(state) as state,
    trim(measure_name) as measure_id,
    to_date(start_date, 'MM/DD/YYYY') as period_start,
    to_date(end_date, 'MM/DD/YYYY') as period_end,
    {{ to_number('number_of_discharges') }} as discharges,
    {{ to_number('excess_readmission_ratio') }} as excess_readmission_ratio,
    {{ to_number('predicted_readmission_rate') }} as predicted_readmission_rate,
    {{ to_number('expected_readmission_rate') }} as expected_readmission_rate
from {{ source('cms', 'readmissions') }}
