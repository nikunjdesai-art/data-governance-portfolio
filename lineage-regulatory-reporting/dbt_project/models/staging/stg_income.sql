-- Schedule RI (year-to-date)
select
    cast("IDRSSD" as integer)                 as idrssd,
    cast(nullif("RIAD4340", '') as bigint)    as net_income_ytd
from {{ source('ffiec_cdr', 'ri') }}
