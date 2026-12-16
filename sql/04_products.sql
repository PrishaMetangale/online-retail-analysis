-- best sellers, fixed: products only, cancellations netted off
select stock_code, max(description) as description,
       sum(case when is_cancel = 0 then qty else 0 end) as units_ordered,
       -sum(case when is_cancel = 1 then qty else 0 end) as units_cancelled,
       sum(qty) as net_units,
       sum(revenue) as net_revenue
from lines
where line_type = 'product'
group by stock_code
order by net_revenue desc;
