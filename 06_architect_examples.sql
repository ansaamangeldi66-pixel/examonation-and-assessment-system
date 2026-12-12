-- Run on the project demo data. Position 9999 is reserved for this example.
BEGIN;

UPDATE assessments
SET instructions = 'Give one example.'
WHERE id = 1
RETURNING id, title, instructions;

INSERT INTO questions (assessment_id, position, prompt)
VALUES (1, 9999, 'Temporary question for the demo');

DELETE FROM questions
WHERE assessment_id = 1 AND position = 9999
RETURNING assessment_id, position, prompt;

ROLLBACK;
