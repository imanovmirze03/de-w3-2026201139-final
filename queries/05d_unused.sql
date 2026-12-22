SELECT c.item_id, c.title
FROM dim_course c
ANTI JOIN fact_registration f ON c.course_key = f.course_key
ORDER BY c.item_id;
