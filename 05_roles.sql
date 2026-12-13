-- Run as database owner with CREATEROLE privilege. Group roles, not login accounts.
DO $$ BEGIN
 IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='exam_admin') THEN CREATE ROLE exam_admin NOLOGIN; END IF;
 IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='exam_student') THEN CREATE ROLE exam_student NOLOGIN; END IF;
END $$;
GRANT USAGE ON SCHEMA public TO exam_admin,exam_student;
GRANT SELECT,INSERT,UPDATE,DELETE ON people,courses,enrollments,assessments,questions,attempts,grades TO exam_admin;
GRANT USAGE,SELECT ON ALL SEQUENCES IN SCHEMA public TO exam_admin;
GRANT SELECT ON assessment_results,report_courses,report_pending,report_pass_rates TO exam_admin;
REVOKE EXECUTE ON PROCEDURE record_grade(integer,integer,integer,text) FROM PUBLIC;
GRANT EXECUTE ON PROCEDURE record_grade(integer,integer,integer,text) TO exam_admin;
GRANT SELECT ON courses TO exam_student;
REVOKE ALL ON people,enrollments,assessments,questions,attempts,grades,assessment_results,report_courses,report_pending,report_pass_rates FROM exam_student;
-- Demonstrate GRANT and REVOKE using harmless course metadata.
GRANT SELECT ON assessments TO exam_student;
REVOKE SELECT ON assessments FROM exam_student;
SELECT has_table_privilege('exam_student','grades','UPDATE') AS student_can_grade,
 has_table_privilege('exam_admin','grades','UPDATE') AS admin_can_grade;
-- Student-specific reads/writes must be enforced by the application using authenticated student_id.
-- These group roles do not implement per-student row security or GUI login.
