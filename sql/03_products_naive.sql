-- first try at "best sellers": every positive line, any stock code
select stock_code, max(description) as description, sum(qty) as units, sum(revenue) as revenue
from lines
where qty > 0
group by stock_code
order by revenue desc
limit 10;
