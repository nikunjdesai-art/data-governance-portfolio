{{ config(severity='warn', store_failures=true) }}
-- Liabilities + minority interest + equity must equal total liabilities and capital
select idrssd, balance_sheet_break from {{ ref('rpt_bank_condition_capital') }}
where balance_sheet_break <> 0
