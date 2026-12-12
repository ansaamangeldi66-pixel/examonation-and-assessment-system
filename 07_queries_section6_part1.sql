-- Section 6, Part 1: 23 queries

-- Query 1. Which final exams are scheduled?
SELECT title, course_id, scheduled_on
FROM assessments
WHERE kind = 'final'
ORDER BY scheduled_on;

-- Query 2. Which assessments are scheduled from 1 to 5 December?
SELECT title, kind, scheduled_on
FROM assessments
WHERE scheduled_on BETWEEN DATE '2026-12-01' AND DATE '2026-12-05'
ORDER BY scheduled_on;

-- Query 3. Which assessments are quizzes or midterms?
SELECT title, kind
FROM assessments
WHERE kind IN ('quiz', 'midterm')
ORDER BY kind, id;

-- Query 4. Which people have a name starting with "Student 1"?
SELECT id, upper(name) AS name_upper, email
FROM people
WHERE name ILIKE 'student 1%'
ORDER BY id;

-- Query 5. Which assessments have no instructions?
SELECT id, title, kind
FROM assessments
WHERE instructions IS NULL
ORDER BY id;

-- Query 6. Which grades contain feedback, and how long is it?
SELECT attempt_id, feedback, length(feedback) AS feedback_length
FROM grades
WHERE feedback IS NOT NULL
ORDER BY attempt_id;

-- Query 7. What is on the second catalog page with three records per page?
SELECT id, title, scheduled_on
FROM assessments
ORDER BY id
LIMIT 3 OFFSET 3;

-- Query 8. How many points can a student lose and still pass?
SELECT title, max_score - pass_score AS points_can_lose,
       CASE WHEN pass_score * 100.0 / max_score > 50 THEN 'high threshold'
            WHEN pass_score * 100.0 / max_score = 50 THEN 'standard threshold'
            ELSE 'low threshold' END AS category
FROM assessments
ORDER BY id;

-- Query 9. Which recent assessments are quizzes or finals?
SELECT title, kind, scheduled_on
FROM assessments
WHERE (kind = 'quiz' OR kind = 'final')
  AND scheduled_on >= DATE '2026-12-01'
ORDER BY scheduled_on;

-- Query 10. On which day of the month is each assessment scheduled?
SELECT concat(title, ' (', kind, ')') AS label,
       extract(DAY FROM scheduled_on) AS day_of_month
FROM assessments
ORDER BY id;

-- Query 11. How many graded results and points does each course have?
SELECT c.code, count(g.score) AS graded, sum(g.score) AS total_points,
       round(avg(g.score), 2) AS average, min(g.score) AS lowest, max(g.score) AS highest
FROM courses c
INNER JOIN assessments a ON a.course_id = c.id
INNER JOIN attempts t ON t.assessment_id = a.id
INNER JOIN grades g ON g.attempt_id = t.id
GROUP BY c.id, c.code
ORDER BY c.code;

-- Query 12. How many attempts does each assessment have, including assessments without answers?
SELECT a.title, count(t.id) AS attempts_count
FROM assessments a
LEFT JOIN attempts t ON t.assessment_id = a.id
GROUP BY a.id, a.title
ORDER BY a.id;

-- Query 13. Which attempts are waiting to be graded?
SELECT t.id AS attempt_id, t.assessment_id, t.student_id, t.submitted_at
FROM grades g
RIGHT JOIN attempts t ON t.id = g.attempt_id
WHERE g.attempt_id IS NULL
ORDER BY t.id;

-- Query 14. How do the sets of students with quiz answers and final answers differ?
SELECT coalesce(q.student_id, f.student_id) AS student_id,
       CASE WHEN q.student_id IS NULL THEN 'final only'
            WHEN f.student_id IS NULL THEN 'quiz only'
            ELSE 'both' END AS answered
FROM (SELECT DISTINCT t.student_id FROM attempts t JOIN assessments a ON a.id = t.assessment_id WHERE a.kind = 'quiz') q
FULL OUTER JOIN
     (SELECT DISTINCT t.student_id FROM attempts t JOIN assessments a ON a.id = t.assessment_id WHERE a.kind = 'final') f
     ON f.student_id = q.student_id
ORDER BY student_id;

-- Query 15. Which combinations of course and assessment type can be planned?
SELECT c.code, k.kind
FROM courses c
CROSS JOIN (SELECT DISTINCT kind FROM assessments) k
ORDER BY c.code, k.kind;

-- Query 16. Which courses received answers from two or more different students?
SELECT c.code, count(DISTINCT t.student_id) AS students
FROM courses c
INNER JOIN assessments a ON a.course_id = c.id
INNER JOIN attempts t ON t.assessment_id = a.id
GROUP BY c.id, c.code
HAVING count(DISTINCT t.student_id) >= 2
ORDER BY c.code;

-- Query 17. Which students have no graded results yet?
SELECT p.id, p.name, count(g.attempt_id) AS graded
FROM people p
LEFT JOIN attempts t ON t.student_id = p.id
LEFT JOIN grades g ON g.attempt_id = t.id
WHERE p.role = 'student'
GROUP BY p.id, p.name
HAVING count(g.attempt_id) = 0
ORDER BY p.id;

-- Query 18. How many attempts are passed, failed and pending in each course?
SELECT c.code,
       sum(CASE WHEN g.score >= a.pass_score THEN 1 ELSE 0 END) AS passed,
       sum(CASE WHEN g.score < a.pass_score THEN 1 ELSE 0 END) AS failed,
       sum(CASE WHEN g.attempt_id IS NULL THEN 1 ELSE 0 END) AS pending
FROM courses c
JOIN assessments a ON a.course_id = c.id
JOIN attempts t ON t.assessment_id = a.id
LEFT JOIN grades g ON g.attempt_id = t.id
GROUP BY c.id, c.code
HAVING count(t.id) >= 2
ORDER BY c.code;

-- Query 19. Which grades are above the system-wide average?
SELECT g.attempt_id, round(100.0 * g.score / a.max_score, 2) AS percent
FROM grades g
JOIN attempts t ON t.id = g.attempt_id
JOIN assessments a ON a.id = t.assessment_id
WHERE 100.0 * g.score / a.max_score >
      (SELECT avg(100.0 * g2.score / a2.max_score)
       FROM grades g2
       JOIN attempts t2 ON t2.id = g2.attempt_id
       JOIN assessments a2 ON a2.id = t2.assessment_id)
ORDER BY percent DESC, g.attempt_id;

-- Query 20. Who retook the same assessment?
WITH repeats AS (
    SELECT student_id, assessment_id, count(*) AS attempts_count
    FROM attempts
    GROUP BY student_id, assessment_id
    HAVING count(*) > 1
)
SELECT p.name, a.title, r.attempts_count
FROM repeats r
JOIN people p ON p.id = r.student_id
JOIN assessments a ON a.id = r.assessment_id;

-- Query 21. How did the number of submissions change week by week?
WITH weekly AS (
    SELECT date_trunc('week', submitted_at AT TIME ZONE 'UTC')::date AS week_start, count(*) AS submissions
    FROM attempts
    GROUP BY 1
)
SELECT week_start, submissions,
       submissions - lag(submissions) OVER (ORDER BY week_start) AS change
FROM weekly
ORDER BY week_start;

-- Query 22. Which students have not submitted an answer in their courses yet?
WITH answered AS (
    SELECT DISTINCT t.student_id, a.course_id
    FROM attempts t
    JOIN assessments a ON a.id = t.assessment_id
),
missing AS (
    SELECT student_id, course_id FROM enrollments
    EXCEPT
    SELECT student_id, course_id FROM answered
)
SELECT p.name, c.code
FROM missing m
JOIN people p ON p.id = m.student_id
JOIN courses c ON c.id = m.course_id
ORDER BY p.id, c.id;

-- Query 23. How far does each graded result deviate from its course average?
WITH results AS (
    SELECT g.attempt_id, a.course_id, 100.0 * g.score / a.max_score AS percent
    FROM grades g
    JOIN attempts t ON t.id = g.attempt_id
    JOIN assessments a ON a.id = t.assessment_id
),
course_avg AS (
    SELECT course_id, avg(percent) AS average
    FROM results
    GROUP BY course_id
)
SELECT r.attempt_id, r.course_id, round(r.percent, 2) AS percent,
       round(v.average, 2) AS course_average,
       round(r.percent - v.average, 2) AS deviation
FROM results r
JOIN course_avg v ON v.course_id = r.course_id
ORDER BY deviation DESC, r.attempt_id;
