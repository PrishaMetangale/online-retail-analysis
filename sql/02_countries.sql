-- sales, customers and order size by country (product lines only)
select country,
       sum(revenue) as net_revenue,
       count(distinct customer_id) as customers,
       count(distinct case when is_cancel = 0 then invoice_no end) as orders
from lines
where line_type = 'product'
group by country
order by net_revenue desc;
