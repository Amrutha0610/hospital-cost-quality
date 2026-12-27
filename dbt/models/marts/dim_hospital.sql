-- One row per hospital found in any source. Hospitals that closed or merged can
-- have cost data but no current profile, so their details come from the cost file.
with candidates as (
    select facility_id, facility_name, city, state, zip_code, 1 as priority, 0 as year
    from {{ ref('stg_hospital_info') }}
    union all
    select facility_id, facility_name, city, state, zip_code, 2, year
    from {{ ref('stg_inpatient') }}
    union all
    select facility_id, facility_name, null, state, null, 3, 0
    from {{ ref('stg_readmissions') }}
),

best as (
    select distinct on (facility_id) *
    from candidates
    order by facility_id, priority, year desc, facility_name
)

select
    best.facility_id,
    best.facility_name,
    best.city,
    best.state,
    best.zip_code,
    coalesce(info.hospital_type, 'Unknown') as hospital_type,
    coalesce(info.ownership, 'Unknown') as ownership,
    info.emergency_services,
    info.overall_rating
from best
left join {{ ref('stg_hospital_info') }} as info using (facility_id)
