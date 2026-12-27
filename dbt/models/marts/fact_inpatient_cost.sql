-- One row per hospital, procedure group and year.
-- Totals are stored so Power BI can sum them; averages can't be averaged safely.
select
    facility_id || '-' || drg_code || '-' || year as cost_key,
    facility_id,
    drg_code,
    year,
    discharges,
    discharges * avg_submitted_charge as total_submitted_charge,
    discharges * avg_total_payment as total_payment,
    discharges * avg_medicare_payment as total_medicare_payment
from {{ ref('stg_inpatient') }}
