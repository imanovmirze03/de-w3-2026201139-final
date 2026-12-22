WITH history AS (
    SELECT s.branch, sum(f.revenue) AS scd2
    FROM fact_registration f JOIN dim_student s USING (student_key)
    GROUP BY s.branch
), today AS (
    SELECT cur.branch, sum(f.revenue) AS scd1
    FROM fact_registration f JOIN dim_student old USING (student_key)
    JOIN dim_student cur ON cur.person_id = old.person_id AND cur.is_current
    GROUP BY cur.branch
)
SELECT coalesce(h.branch, t.branch) AS branch, coalesce(scd2,0) AS historical,
       coalesce(scd1,0) AS current_branch, coalesce(scd1,0) - coalesce(scd2,0) AS delta
FROM history h FULL JOIN today t USING (branch)
ORDER BY branch;
