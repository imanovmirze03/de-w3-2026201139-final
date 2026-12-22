WITH sales AS (
    SELECT d.month_start, f.course_key, sum(f.quantity) AS units,
           sum(f.revenue) AS revenue
    FROM fact_registration f JOIN dim_date d USING (date_key)
    GROUP BY d.month_start, f.course_key
)
SELECT s.month_start, c.item_id, c.title, s.units, s.revenue,
       dense_rank() OVER (PARTITION BY s.month_start ORDER BY s.units DESC) AS position_no
FROM sales s JOIN dim_course c USING (course_key)
QUALIFY position_no <= 3
ORDER BY s.month_start, position_no, c.item_id;
