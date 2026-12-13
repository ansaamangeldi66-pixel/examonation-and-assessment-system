-- Replace NULL::text with a course code, e.g. 'DB'::text, for every query.
-- In Python use a bound parameter instead of a literal; do not concatenate input.
-- KPI: attempts, graded, pending, average percentage, pass rate.
WITH filtered AS (SELECT * FROM assessment_results WHERE (NULL::text IS NULL OR course=NULL::text))
SELECT COUNT(*) AS attempts,COUNT(score) AS graded,COUNT(*)-COUNT(score) AS pending,ROUND(AVG(percent),2) AS avg_percent,ROUND(100.0*COUNT(*) FILTER(WHERE result='passed')/NULLIF(COUNT(score),0),2) AS pass_rate FROM filtered;
-- Chart 1: average percentage by course
SELECT course,ROUND(AVG(percent),2) AS avg_percent FROM assessment_results WHERE (NULL::text IS NULL OR course=NULL::text) GROUP BY course ORDER BY course;
-- Chart 2: result distribution
SELECT result,COUNT(*) AS attempts FROM assessment_results WHERE (NULL::text IS NULL OR course=NULL::text) GROUP BY result ORDER BY result;
-- Chart 3: submissions per day (UTC)
SELECT (submitted_at AT TIME ZONE 'UTC')::date AS day,COUNT(*) AS attempts FROM assessment_results WHERE (NULL::text IS NULL OR course=NULL::text) GROUP BY day ORDER BY day;
-- Analytical table
SELECT course,assessment_id,assessment,COUNT(*) AS attempts,COUNT(score) AS graded,ROUND(AVG(percent),2) AS avg_percent,COUNT(*) FILTER(WHERE result='pending') AS pending FROM assessment_results WHERE (NULL::text IS NULL OR course=NULL::text) GROUP BY course,assessment_id,assessment ORDER BY course,assessment_id;
-- Filter choices
SELECT code,title FROM courses ORDER BY code;
