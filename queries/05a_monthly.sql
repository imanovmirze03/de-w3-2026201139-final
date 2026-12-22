WITH monthly AS (
    SELECT f.branch_key, d.month_start, count(*) AS events, sum(f.revenue) AS revenue
    FROM fact_registration f JOIN dim_date d USING (date_key)
    GROUP BY f.branch_key, d.month_start
)
SELECT b.branch_name, m.month_start, m.events, m.revenue
FROM monthly m JOIN dim_branch b USING (branch_key)
ORDER BY b.branch_name, m.month_start;
