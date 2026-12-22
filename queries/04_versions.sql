WITH most_changes AS (
    SELECT person_id, count(*) - 1 AS changes_count
    FROM dim_student GROUP BY person_id
    QUALIFY dense_rank() OVER (ORDER BY count(*) DESC) = 1
)
SELECT s.person_id, s.student_key, s.name, s.branch, s.plan, s.valid_from,
       s.valid_to, s.is_current, m.changes_count
FROM dim_student s JOIN most_changes m USING (person_id)
ORDER BY s.person_id, s.valid_from;
