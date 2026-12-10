-- One row per reporting institution (panel of reporters)
select
    cast("IDRSSD" as integer)                                   as idrssd,
    cast(nullif(trim("FDIC Certificate Number"), '') as integer) as fdic_cert,
    trim("Financial Institution Name")                           as bank_name,
    trim("Financial Institution State")                          as state,
    trim("Financial Institution Filing Type")                    as filing_type
from {{ source('ffiec_cdr', 'por') }}
