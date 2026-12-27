select distinct year
from {{ ref('stg_inpatient') }}
