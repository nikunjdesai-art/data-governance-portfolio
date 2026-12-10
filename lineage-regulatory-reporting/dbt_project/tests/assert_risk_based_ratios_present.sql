{{ config(severity='warn', store_failures=true) }}
-- Banks not using the community bank leverage ratio must report a CET1 ratio
select idrssd, bank_name from {{ ref('rpt_bank_condition_capital') }}
where coalesce(cblr_opt_in, false) = false and cet1_ratio is null
