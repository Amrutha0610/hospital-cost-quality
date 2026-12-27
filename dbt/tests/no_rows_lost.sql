-- Fails if any cost row or payment goes missing between staging and the mart.
with staged as (
    select sum(discharges) as discharges, sum(discharges * avg_total_payment) as payment
    from {{ ref('stg_inpatient') }}
),

mart as (
    select sum(discharges) as discharges, sum(total_payment) as payment
    from {{ ref('mart_hospital_year') }}
)

select *
from staged cross join mart
where staged.discharges is distinct from mart.discharges
   or abs(staged.payment - mart.payment) > 1
