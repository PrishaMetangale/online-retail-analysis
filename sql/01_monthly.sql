-- product sales per month, net of cancellations (dec 2011 left out, data stops on the 9th)
select substr(invoice_date, 1, 7) as month,
       sum(revenue) as net_revenue,
       count(distinct case when is_cancel = 0 then invoice_no end) as orders,
       count(distinct customer_id) as customers
from lines
where line_type = 'product'
  and partial_month = 0
group by month
order by month;
