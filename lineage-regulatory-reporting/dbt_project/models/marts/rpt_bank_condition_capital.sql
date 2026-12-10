-- Regulatory-style report: bank condition and capital summary, one row per bank for the quarter.
select
    i.idrssd,
    i.fdic_cert,
    i.bank_name,
    i.state,
    i.filing_type,
    cast('{{ var("report_date") }}' as date)                       as report_date,
    b.total_assets,
    b.net_loans_and_leases,
    b.total_deposits,
    b.total_liabilities,
    b.total_equity_capital,
    p.net_income_ytd,
    c.tier1_capital,
    c.tier1_leverage_ratio,
    c.cet1_ratio,
    c.total_risk_based_capital_ratio,
    c.risk_weighted_assets,
    c.cblr_opt_in,
    b.total_liabilities_and_capital
      - (b.total_liabilities + coalesce(b.minority_interest, 0) + b.total_equity_capital) as balance_sheet_break
from {{ ref('stg_institutions') }} i
left join {{ ref('stg_balance_sheet') }}      b on b.idrssd = i.idrssd
left join {{ ref('stg_income') }}             p on p.idrssd = i.idrssd
left join {{ ref('stg_regulatory_capital') }} c on c.idrssd = i.idrssd
