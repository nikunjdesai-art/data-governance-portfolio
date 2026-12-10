{{ config(severity='warn', store_failures=true) }}
-- Tier 1 leverage ratio is a percentage; values outside 0-100 indicate a unit or capture error
select idrssd, bank_name, tier1_leverage_ratio from {{ ref('rpt_bank_condition_capital') }}
where tier1_leverage_ratio < 0 or tier1_leverage_ratio > 100
