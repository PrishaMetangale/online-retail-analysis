-- net product sales per country, spring (mar-may) vs autumn (sep-nov) 2011
select country,
       sum(case when substr(invoice_date, 6, 2) in ('03', '04', '05') then revenue else 0 end) as spring,
       sum(case when substr(invoice_date, 6, 2) in ('09', '10', '11') then revenue else 0 end) as autumn,
       count(distinct customer_id) as customers
from lines
where line_type = 'product'
  and invoice_date >= '2011-03-01' and invoice_date < '2011-12-01'
group by country
order by autumn desc;
