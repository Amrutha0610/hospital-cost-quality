-- One row per hospital and year: payments compared with state peers, beside quality.
--
-- cost_index = actual payments / what peers would have been paid for the same
-- mix of procedure groups. A hospital is left out of its own peer average.
-- 1.00 is in line with peers; 1.10 is 10% higher.
with costs as (
    select f.*, h.state
    from {{ ref('fact_inpatient_cost') }} as f
    join {{ ref('dim_hospital') }} as h using (facility_id)
),

with_peers as (
    select
        *,
        count(*) over peers - 1 as peer_hospitals,
        sum(total_payment) over peers - total_payment as peer_payment,
        sum(discharges) over peers - discharges as peer_discharges
    from costs
    window peers as (partition by state, drg_code, year)
),

expected as (
    select
        *,
        case
            when peer_hospitals >= {{ var('min_peer_hospitals') }}
            then discharges * peer_payment / nullif(peer_discharges, 0)
        end as expected_payment
    from with_peers
),

hospital_year as (
    select
        facility_id,
        year,
        sum(discharges) as discharges,
        sum(total_payment) as total_payment,
        sum(total_payment) filter (where expected_payment is not null)
            as comparable_payment,
        sum(expected_payment) as expected_payment
    from expected
    group by facility_id, year
),

quality as (
    select
        facility_id,
        avg(excess_readmission_ratio) as avg_excess_readmission_ratio,
        count(excess_readmission_ratio) as readmission_measures
    from {{ ref('fact_readmission') }}
    group by facility_id
),

combined as (
    select
        c.facility_id || '-' || c.year as hospital_year_key,
        c.facility_id,
        c.year,
        c.discharges,
        c.total_payment,
        c.comparable_payment,
        c.expected_payment,
        c.comparable_payment / nullif(c.expected_payment, 0) as cost_index,
        c.comparable_payment / nullif(c.total_payment, 0) as share_of_payment_compared,
        q.avg_excess_readmission_ratio,
        coalesce(q.readmission_measures, 0) as readmission_measures
    from hospital_year as c
    left join quality as q using (facility_id)
)

select
    *,
    -- Null when either side is missing: "unknown" is not the same as "no".
    case
        when cost_index is not null and avg_excess_readmission_ratio is not null
        then cost_index >= {{ var('high_cost_index') }}
            and avg_excess_readmission_ratio > 1
    end as is_high_cost_low_quality
from combined
