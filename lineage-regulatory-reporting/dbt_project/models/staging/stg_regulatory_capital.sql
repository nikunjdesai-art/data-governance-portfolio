-- Schedule RC-R Part I. RCFA items for FFIEC 031 filers, RCOA for 041/051.
-- Ratios arrive as text with a percent sign (e.g. '12.0487%') and are cast to numbers here.
-- Banks that opt into the community bank leverage ratio (RCOALE74 = 1) do not report risk-based items.
select
    cast("IDRSSD" as integer)                                                     as idrssd,
    cast(nullif("RCOALE74", '') as integer) = 1                                   as cblr_opt_in,
    cast(coalesce(nullif("RCFA8274", ''), nullif("RCOA8274", '')) as bigint)      as tier1_capital,
    cast(replace(coalesce(nullif("RCFA7204", ''), nullif("RCOA7204", '')), '%', '') as double)      as tier1_leverage_ratio,
    cast(replace(coalesce(nullif("RCFAP793", ''), nullif("RCOAP793", '')), '%', '') as double)      as cet1_ratio,
    cast(replace(coalesce(nullif("RCFA7205", ''), nullif("RCOA7205", '')), '%', '') as double)      as total_risk_based_capital_ratio,
    cast(coalesce(nullif("RCFAA223", ''), nullif("RCOAA223", '')) as bigint)      as risk_weighted_assets
from {{ source('ffiec_cdr', 'rcri') }}
