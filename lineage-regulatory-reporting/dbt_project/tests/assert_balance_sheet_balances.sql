{{ config(severity='warn', store_failures=true) }}
-- Total assets must equal total liabilities and capital (RC item 12 = item 29)
select idrssd, total_assets, total_liabilities, total_equity_capital
from {{ ref('rpt_bank_condition_capital') }}
join {{ ref('stg_balance_sheet') }} using (idrssd, total_assets, total_liabilities, total_equity_capital)
where total_assets <> total_liabilities_and_capital
