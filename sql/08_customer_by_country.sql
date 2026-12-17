-- net sales per customer within each country (to see how much a market leans on one buyer)
select country, customer_id, sum(revenue) as net_sales
from lines
where line_type = 'product' and customer_id is not null
group by country, customer_id;
