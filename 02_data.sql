-- Run this script after 01_schema.sql in a new database.
BEGIN;

INSERT INTO people (name, email, role) VALUES
    ('Exam Administrator', 'admin@exam.test', 'admin'),
    ('Student 1', 'student1@exam.test', 'student'),
    ('Student 2', 'student2@exam.test', 'student'),
    ('Student 3', 'student3@exam.test', 'student'),
    ('Student 4', 'student4@exam.test', 'student'),
    ('Student 5', 'student5@exam.test', 'student'),
    ('Student 6', 'student6@exam.test', 'student'),
    ('Student 7', 'student7@exam.test', 'student'),
    ('Student 8', 'student8@exam.test', 'student'),
    ('Student 9', 'student9@exam.test', 'student'),
    ('Student 10', 'student10@exam.test', 'student'),
    ('Student 11', 'student11@exam.test', 'student'),
    ('Student 12', 'student12@exam.test', 'student');

INSERT INTO courses (code, title) VALUES
    ('DB', 'Databases'),
    ('WEB', 'Web Development'),
    ('STAT', 'Statistics'),
    ('DSA', 'Algorithms');

-- Give all demo students access to the four demo courses.
INSERT INTO enrollments (course_id, student_id) VALUES
    (1, 2),
    (1, 3),
    (1, 4),
    (1, 5),
    (1, 6),
    (1, 7),
    (1, 8),
    (1, 9),
    (1, 10),
    (1, 11),
    (1, 12),
    (1, 13),
    (2, 2),
    (2, 3),
    (2, 4),
    (2, 5),
    (2, 6),
    (2, 7),
    (2, 8),
    (2, 9),
    (2, 10),
    (2, 11),
    (2, 12),
    (2, 13),
    (3, 2),
    (3, 3),
    (3, 4),
    (3, 5),
    (3, 6),
    (3, 7),
    (3, 8),
    (3, 9),
    (3, 10),
    (3, 11),
    (3, 12),
    (3, 13),
    (4, 2),
    (4, 3),
    (4, 4),
    (4, 5),
    (4, 6),
    (4, 7),
    (4, 8),
    (4, 9),
    (4, 10),
    (4, 11),
    (4, 12),
    (4, 13);

INSERT INTO assessments (course_id, title, kind, scheduled_on, max_score, pass_score, instructions) VALUES
    (1, 'Assessment 1', 'quiz', '2026-12-10', 100, 50, NULL),
    (2, 'Assessment 2', 'midterm', '2026-12-09', 100, 50, 'Explain your reasoning.'),
    (3, 'Assessment 3', 'final', '2026-12-08', 100, 50, NULL),
    (4, 'Assessment 4', 'quiz', '2026-12-07', 100, 50, 'Explain your reasoning.'),
    (1, 'Assessment 5', 'midterm', '2026-12-06', 100, 50, NULL),
    (2, 'Assessment 6', 'final', '2026-12-05', 100, 50, 'Explain your reasoning.'),
    (3, 'Assessment 7', 'quiz', '2026-12-04', 100, 50, NULL),
    (4, 'Assessment 8', 'midterm', '2026-12-03', 100, 50, 'Explain your reasoning.'),
    (1, 'Assessment 9', 'final', '2026-12-02', 100, 50, NULL),
    (2, 'Assessment 10', 'quiz', '2026-12-01', 100, 50, 'Explain your reasoning.'),
    (3, 'Assessment 11', 'midterm', '2026-11-30', 100, 50, NULL),
    (4, 'Assessment 12', 'final', '2026-11-29', 100, 50, 'Explain your reasoning.');

INSERT INTO questions (assessment_id, position, prompt) VALUES
    (1, 1, 'Explain the difference between WHERE and HAVING with an example.'),
    (2, 1, 'Explain the difference between an HTML label and a placeholder.'),
    (3, 1, 'Explain what a p-value measures in a hypothesis test.'),
    (4, 1, 'Compare the time complexity of linear and binary search.'),
    (5, 1, 'Explain the difference between WHERE and HAVING with an example.'),
    (6, 1, 'Explain the difference between an HTML label and a placeholder.'),
    (7, 1, 'Explain what a p-value measures in a hypothesis test.'),
    (8, 1, 'Compare the time complexity of linear and binary search.'),
    (9, 1, 'Explain the difference between WHERE and HAVING with an example.'),
    (10, 1, 'Explain the difference between an HTML label and a placeholder.'),
    (11, 1, 'Explain what a p-value measures in a hypothesis test.'),
    (12, 1, 'Compare the time complexity of linear and binary search.');

INSERT INTO attempts (assessment_id, student_id, attempt_no, submitted_at, response) VALUES
    (1, 2, 1, '2026-12-10 09:00:00+00', 'Sample response 1'),
    (2, 3, 1, '2026-12-09 09:00:00+00', 'Sample response 2'),
    (3, 4, 1, '2026-12-08 09:00:00+00', 'Sample response 3'),
    (4, 5, 1, '2026-12-07 09:00:00+00', 'Sample response 4'),
    (5, 6, 1, '2026-12-06 09:00:00+00', 'Sample response 5'),
    (6, 7, 1, '2026-12-05 09:00:00+00', 'Sample response 6'),
    (7, 8, 1, '2026-12-04 09:00:00+00', 'Sample response 7'),
    (8, 9, 1, '2026-12-03 09:00:00+00', 'Sample response 8'),
    (9, 10, 1, '2026-12-02 09:00:00+00', 'Sample response 9'),
    (10, 11, 1, '2026-12-01 09:00:00+00', 'Sample response 10'),
    (11, 12, 1, '2026-11-30 09:00:00+00', 'Sample response 11'),
    (12, 13, 1, '2026-11-29 09:00:00+00', 'Sample response 12'),
    (1, 2, 2, '2026-11-28 09:00:00+00', 'Sample response 13');

INSERT INTO grades (attempt_id, grader_id, score, feedback) VALUES
    (1, 1, 35, NULL),
    (2, 1, 40, 'Review the examples.'),
    (3, 1, 45, NULL),
    (4, 1, 50, 'Review the examples.'),
    (5, 1, 55, NULL),
    (6, 1, 60, 'Review the examples.'),
    (7, 1, 65, NULL),
    (8, 1, 70, 'Review the examples.'),
    (9, 1, 75, NULL),
    (10, 1, 80, 'Review the examples.');

UPDATE assessments
SET instructions = 'Answer in two or three sentences.'
WHERE id = 1;

INSERT INTO questions (assessment_id, position, prompt)
VALUES (1, 99, 'Temporary question');

DELETE FROM questions
WHERE assessment_id = 1 AND position = 99;

-- Add 36 extra attempts. New attempt IDs are 14 to 49.
INSERT INTO attempts (assessment_id, student_id, attempt_no, submitted_at, response) VALUES
    (1, 3, 1, '2026-12-10 10:00:00+05', 'Extra sample response'),
    (1, 7, 1, '2026-12-10 10:00:00+05', 'Extra sample response'),
    (1, 11, 1, '2026-12-10 10:00:00+05', 'Extra sample response'),
    (2, 2, 1, '2026-12-09 10:00:00+05', 'Extra sample response'),
    (2, 6, 1, '2026-12-09 10:00:00+05', 'Extra sample response'),
    (2, 10, 1, '2026-12-09 10:00:00+05', 'Extra sample response'),
    (3, 5, 1, '2026-12-08 10:00:00+05', 'Extra sample response'),
    (3, 9, 1, '2026-12-08 10:00:00+05', 'Extra sample response'),
    (3, 13, 1, '2026-12-08 10:00:00+05', 'Extra sample response'),
    (4, 4, 1, '2026-12-07 10:00:00+05', 'Extra sample response'),
    (4, 8, 1, '2026-12-07 10:00:00+05', 'Extra sample response'),
    (4, 12, 1, '2026-12-07 10:00:00+05', 'Extra sample response'),
    (5, 3, 1, '2026-12-06 10:00:00+05', 'Extra sample response'),
    (5, 7, 1, '2026-12-06 10:00:00+05', 'Extra sample response'),
    (5, 11, 1, '2026-12-06 10:00:00+05', 'Extra sample response'),
    (6, 2, 1, '2026-12-05 10:00:00+05', 'Extra sample response'),
    (6, 6, 1, '2026-12-05 10:00:00+05', 'Extra sample response'),
    (6, 10, 1, '2026-12-05 10:00:00+05', 'Extra sample response'),
    (7, 5, 1, '2026-12-04 10:00:00+05', 'Extra sample response'),
    (7, 9, 1, '2026-12-04 10:00:00+05', 'Extra sample response'),
    (7, 13, 1, '2026-12-04 10:00:00+05', 'Extra sample response'),
    (8, 4, 1, '2026-12-03 10:00:00+05', 'Extra sample response'),
    (8, 8, 1, '2026-12-03 10:00:00+05', 'Extra sample response'),
    (8, 12, 1, '2026-12-03 10:00:00+05', 'Extra sample response'),
    (9, 3, 1, '2026-12-02 10:00:00+05', 'Extra sample response'),
    (9, 7, 1, '2026-12-02 10:00:00+05', 'Extra sample response'),
    (9, 11, 1, '2026-12-02 10:00:00+05', 'Extra sample response'),
    (10, 2, 1, '2026-12-01 10:00:00+05', 'Extra sample response'),
    (10, 6, 1, '2026-12-01 10:00:00+05', 'Extra sample response'),
    (10, 10, 1, '2026-12-01 10:00:00+05', 'Extra sample response'),
    (11, 5, 1, '2026-11-30 10:00:00+05', 'Extra sample response'),
    (11, 9, 1, '2026-11-30 10:00:00+05', 'Extra sample response'),
    (11, 13, 1, '2026-11-30 10:00:00+05', 'Extra sample response'),
    (12, 4, 1, '2026-11-29 10:00:00+05', 'Extra sample response'),
    (12, 8, 1, '2026-11-29 10:00:00+05', 'Extra sample response'),
    (12, 12, 1, '2026-11-29 10:00:00+05', 'Extra sample response');

-- Add 32 grades. Seven attempts still have no grade.
INSERT INTO grades (attempt_id, grader_id, score) VALUES
    (11, 1, 75),
    (12, 1, 92),
    (13, 1, 38),
    (14, 1, 55),
    (16, 1, 89),
    (17, 1, 35),
    (18, 1, 52),
    (19, 1, 69),
    (21, 1, 32),
    (22, 1, 49),
    (23, 1, 66),
    (24, 1, 83),
    (26, 1, 46),
    (27, 1, 63),
    (28, 1, 80),
    (29, 1, 97),
    (31, 1, 60),
    (32, 1, 77),
    (33, 1, 94),
    (34, 1, 40),
    (36, 1, 74),
    (37, 1, 91),
    (38, 1, 37),
    (39, 1, 54),
    (41, 1, 88),
    (42, 1, 34),
    (43, 1, 51),
    (44, 1, 68),
    (46, 1, 31),
    (47, 1, 48),
    (48, 1, 65),
    (49, 1, 82);

COMMIT;
