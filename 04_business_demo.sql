-- Objects already exist in architect schema. Run on demo database.
SELECT percentage(75,100) AS percent;
SELECT pg_get_functiondef('percentage(integer,integer)'::regprocedure);
SELECT pg_get_functiondef('record_grade(integer,integer,integer,text)'::regprocedure);
SELECT pg_get_functiondef('validate_grade()'::regprocedure);
SELECT pg_get_triggerdef(oid) FROM pg_trigger WHERE tgrelid='grades'::regclass AND NOT tgisinternal;
-- Demonstrate successful commit without changing original score or feedback.
BEGIN;
CALL record_grade(1,1,35,NULL);
COMMIT;
-- Demonstrate insert of a grade, then undo it.
BEGIN;
CALL record_grade(15,1,85,'Demo');
SELECT * FROM grades WHERE attempt_id=15;
ROLLBACK;
-- Savepoint: undo only the second operation.
BEGIN;
CALL record_grade(15,1,85,'Demo');
SAVEPOINT first_grade;
CALL record_grade(20,1,90,'Demo');
ROLLBACK TO SAVEPOINT first_grade;
SELECT * FROM grades WHERE attempt_id IN (15,20);
ROLLBACK;
-- Run each negative test separately. Expected: exception; no change.
-- CALL record_grade(1,1,101,'Invalid score');
-- CALL record_grade(1,2,70,'Invalid grader');
