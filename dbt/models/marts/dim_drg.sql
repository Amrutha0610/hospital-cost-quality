-- One row per procedure group, using the wording from the latest year.
select distinct on (drg_code)
    drg_code,
    drg_description,
    drg_code || ' - ' || drg_description as drg_label
from {{ ref('stg_inpatient') }}
order by drg_code, year desc, drg_description
