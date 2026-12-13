-- 24: Course / assessment type subtotals
SELECT course, kind, GROUPING(course,kind) AS level, COUNT(*) AS attempts, COUNT(score) AS graded, ROUND(AVG(percent),2) AS avg_percent FROM assessment_results GROUP BY ROLLUP(course,kind) ORDER BY course,kind;
-- 25: Monthly / daily submissions
SELECT DATE_TRUNC('month',submitted_at AT TIME ZONE 'UTC')::date AS month, (submitted_at AT TIME ZONE 'UTC')::date AS day, COUNT(*) AS attempts FROM assessment_results GROUP BY ROLLUP(DATE_TRUNC('month',submitted_at AT TIME ZONE 'UTC')::date,(submitted_at AT TIME ZONE 'UTC')::date) ORDER BY month,day;
-- 26: Course / assessment pass counts
SELECT course, assessment_id, COUNT(score) AS graded, SUM(CASE WHEN result='passed' THEN 1 ELSE 0 END) AS passed FROM assessment_results GROUP BY ROLLUP(course,assessment_id) ORDER BY course,assessment_id;
-- 27: Course and result in all combinations
SELECT course,result,GROUPING(course,result) AS level,COUNT(*) AS attempts FROM assessment_results GROUP BY CUBE(course,result) ORDER BY course,result;
-- 28: Assessment type and result in all combinations
SELECT kind,result,COUNT(*) AS attempts,COUNT(DISTINCT student_id) AS students FROM assessment_results GROUP BY CUBE(kind,result) ORDER BY kind,result;
-- 29: Compare courses and assessment types independently
SELECT course,kind,MIN(score) AS min_score,MAX(score) AS max_score,SUM(score) AS total_score,ROUND(AVG(percent),2) AS avg_percent FROM assessment_results GROUP BY GROUPING SETS ((course),(kind),()) ORDER BY course,kind;
-- 30: Identify groups with at least two attempts
SELECT course,kind,COUNT(*) AS attempts,COUNT(*) FILTER (WHERE result='pending') AS pending FROM assessment_results GROUP BY GROUPING SETS ((course),(kind),()) HAVING COUNT(*)>=2 ORDER BY course,kind;
