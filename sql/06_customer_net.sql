-- net spend per customer, cancellations included
select customer_id, max(country) as country, sum(revenue) as net_spend
from lines
where customer_id is not null
  and line_type = 'product'
group by customer_id;
