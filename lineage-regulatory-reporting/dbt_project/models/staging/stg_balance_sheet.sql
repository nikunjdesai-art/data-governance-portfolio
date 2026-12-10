-- Schedule RC. FFIEC 031 filers (banks with foreign offices) report consolidated RCFD items;
-- FFIEC 041/051 filers report domestic RCON items. Total deposits = domestic (RCON2200) + foreign (RCFN2200).
select
    cast("IDRSSD" as integer)                                                        as idrssd,
    cast(coalesce(nullif("RCFD2170", ''), nullif("RCON2170", '')) as bigint)         as total_assets,
    cast(coalesce(nullif("RCFDB529", ''), nullif("RCONB529", '')) as bigint)         as net_loans_and_leases,
    cast(nullif("RCON2200", '') as bigint)
      + coalesce(cast(nullif("RCFN2200", '') as bigint), 0)                          as total_deposits,
    cast(coalesce(nullif("RCFD2948", ''), nullif("RCON2948", '')) as bigint)         as total_liabilities,
    cast(coalesce(nullif("RCFD3000", ''), nullif("RCON3000", '')) as bigint)         as minority_interest,
    cast(coalesce(nullif("RCFD3210", ''), nullif("RCON3210", '')) as bigint)         as total_equity_capital,
    cast(coalesce(nullif("RCFD3300", ''), nullif("RCON3300", '')) as bigint)         as total_liabilities_and_capital
from {{ source('ffiec_cdr', 'rc') }}
