INSERT INTO dim_student
WITH history AS (
    SELECT person_id, name, branch, plan,
           (SELECT min(full_date) FROM dim_date) AS valid_from
    FROM people
    UNION ALL
    SELECT c.person_id, p.name, c.new_branch, c.new_plan, c.changed_at
    FROM changes c JOIN people p USING (person_id)
), compared AS (
    SELECT *, lag(branch) OVER w AS prev_branch, lag(plan) OVER w AS prev_plan
    FROM history WINDOW w AS (PARTITION BY person_id ORDER BY valid_from)
), versions AS (
    SELECT person_id, name, branch, plan, valid_from,
           lead(valid_from) OVER (PARTITION BY person_id ORDER BY valid_from) AS valid_to
    FROM compared
    WHERE branch IS DISTINCT FROM prev_branch OR plan IS DISTINCT FROM prev_plan
)
SELECT row_number() OVER (ORDER BY person_id, valid_from), person_id, name,
       branch, plan, valid_from, valid_to, valid_to IS NULL
FROM versions;
