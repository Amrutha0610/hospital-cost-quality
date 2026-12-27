select
    lpad(trim(facility_id), 6, '0') as facility_id,
    initcap(trim(facility_name)) as facility_name,
    initcap(trim(citytown)) as city,
    trim(state) as state,
    lpad(trim(zip_code), 5, '0') as zip_code,
    trim(hospital_type) as hospital_type,
    trim(hospital_ownership) as ownership,
    trim(emergency_services) as emergency_services,
    {{ to_number('hospital_overall_rating') }}::int as overall_rating
from {{ source('cms', 'hospital_info') }}
