WITH monthly AS (
    SELECT b.branch_name, d.month_start, sum(f.revenue) AS revenue, count(*) AS events
    FROM fact_registration f JOIN dim_date d USING (date_key)
    JOIN dim_branch b USING (branch_key)
    GROUP BY b.branch_name, d.month_start
), previous AS (
    SELECT *, lag(revenue) OVER w AS prior_revenue, lag(events) OVER w AS prior_events
    FROM monthly WINDOW w AS (PARTITION BY branch_name ORDER BY month_start)
)
SELECT branch_name, month_start, revenue, prior_revenue,
       round(100.0 * (revenue - prior_revenue) / nullif(prior_revenue, 0), 2) AS revenue_pct,
       events, round(100.0 * (events - prior_events) / nullif(prior_events, 0), 2) AS events_pct
FROM previous ORDER BY branch_name, month_start;
