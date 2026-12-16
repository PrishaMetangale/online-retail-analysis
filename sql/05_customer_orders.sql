-- one row per customer order (cohorts and rfm are worked out in python)
select customer_id, invoice_no, min(invoice_date) as order_time, country,
       sum(revenue) as order_value
from lines
where customer_id is not null
  and line_type = 'product'
  and is_cancel = 0
group by customer_id, invoice_no, country;
