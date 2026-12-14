
import streamlit as st
import pandas as pd
import psycopg2
from styles import navigation
from database import get_connection


def read_data(password, query, params=()):
    conn = get_connection(password)

    try:
        return pd.read_sql_query(query, conn, params=params)
    finally:
        conn.close()


def show_table(data, message):
    if data.empty:
        st.info(message)
    else:
        st.dataframe(
            data,
            use_container_width=True,
            hide_index=True
        )


def show_student(db_password, user):

    if not user or user["role"] != "student":
        st.error("Access denied.")
        return

    try:
        student_panel(db_password, user)

    except psycopg2.OperationalError:
        st.error("Database is unavailable. Please try again.")

    except (psycopg2.Error, pd.errors.DatabaseError):
        st.error("Database operation failed.")


def student_panel(db_password, user):

    student_id = user["id"]

    st.caption("STUDENT SERVICES / ACADEMIC PORTAL")

    page = navigation(
        [
            "Dashboard",
            "My Courses",
            "My Assessments",
            "Take Assessment",
            "My Grades"
        ],
        key="student_navigation"
    )

    if page == "Dashboard":

        st.subheader("Student Dashboard")
        st.title(f"Welcome, {user['name']}")
        st.caption("Your academic progress at a glance.")

        courses = read_data(db_password, """
            SELECT COUNT(*) AS total
            FROM enrollments
            WHERE student_id = %s
        """, (student_id,))

        attempts = read_data(db_password, """
            SELECT COUNT(*) AS total
            FROM attempts
            WHERE student_id = %s
        """, (student_id,))

        grades = read_data(db_password, """
            SELECT ROUND(AVG(g.score), 2) AS average
            FROM grades g
            JOIN attempts a ON g.attempt_id = a.id
            WHERE a.student_id = %s
        """, (student_id,))

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "My Courses",
            int(courses.iloc[0, 0])
        )

        col2.metric(
            "Total Attempts",
            int(attempts.iloc[0, 0])
        )

        average = grades.iloc[0, 0]

        col3.metric(
            "Average Score",
            "—" if pd.isna(average) else float(average)
        )

    elif page == "My Courses":

        st.subheader("My Courses")

        data = read_data(db_password, """
            SELECT c.code, c.title
            FROM courses c
            JOIN enrollments e ON c.id = e.course_id
            WHERE e.student_id = %s
            ORDER BY c.title
        """, (student_id,))

        show_table(
            data,
            "You are not enrolled in any courses."
        )

    elif page == "My Assessments":

        st.subheader("My Assessments")

        data = read_data(db_password, """
            SELECT c.title AS course,
                   a.title AS assessment,
                   a.kind,
                   a.scheduled_on,
                   a.max_score,
                   a.pass_score,
                   a.instructions
            FROM assessments a
            JOIN courses c ON a.course_id = c.id
            JOIN enrollments e ON c.id = e.course_id
            WHERE e.student_id = %s
            ORDER BY a.scheduled_on
        """, (student_id,))

        show_table(
            data,
            "No assessments available."
        )

    elif page == "Take Assessment":

        st.subheader("Take Assessment")

        assessments = read_data(db_password, """
            SELECT a.id,
                   a.title,
                   c.title AS course,
                   a.instructions
            FROM assessments a
            JOIN courses c ON a.course_id = c.id
            JOIN enrollments e ON c.id = e.course_id
            WHERE e.student_id = %s
            ORDER BY a.id
        """, (student_id,))

        if assessments.empty:
            st.info("No assessments available.")
            return

        options = {
            int(row["id"]): f"{row['course']} - {row['title']}"
            for _, row in assessments.iterrows()
        }

        assessment_id = st.selectbox(
            "Select Assessment",
            options=list(options.keys()),
            format_func=lambda x: options[x]
        )

        selected = assessments[
            assessments["id"] == assessment_id
        ].iloc[0]

        if pd.notna(selected["instructions"]):
            st.info(selected["instructions"])

        questions = read_data(db_password, """
            SELECT id, position, prompt
            FROM questions
            WHERE assessment_id = %s
            ORDER BY position
        """, (assessment_id,))

        if questions.empty:
            st.warning("No questions available.")
            return

        with st.form(f"assessment_{assessment_id}"):

            answers = []

            for _, question in questions.iterrows():

                st.write(
                    f"Question {question['position']}: "
                    f"{question['prompt']}"
                )

                answer = st.text_area(
                    "Your answer",
                    key=f"answer_{student_id}_{question['id']}"
                )

                answers.append(answer)

            submitted = st.form_submit_button(
                "Submit Assessment"
            )

        if submitted:

            if any(not answer.strip() for answer in answers):
                st.warning("Please answer all questions.")
                return

            response = "\n\n".join(
                f"Question {position}: {answer}"
                for position, answer in zip(
                    questions["position"],
                    answers
                )
            )

            conn = get_connection(db_password)

            try:

                with conn.cursor() as cursor:

                    cursor.execute("""
                        INSERT INTO attempts
                        (
                            assessment_id,
                            student_id,
                            attempt_no,
                            response
                        )
                        SELECT %s, %s,
                               COALESCE(MAX(attempt_no), 0) + 1,
                               %s
                        FROM attempts
                        WHERE assessment_id = %s
                        AND student_id = %s
                    """, (
                        assessment_id,
                        student_id,
                        response,
                        assessment_id,
                        student_id
                    ))

                conn.commit()

                st.success(
                    "Assessment submitted successfully!"
                )

            except psycopg2.Error:

                conn.rollback()

                st.error(
                    "Unable to submit assessment. Please try again."
                )

            finally:
                conn.close()

    elif page == "My Grades":

        st.subheader("My Grades")

        data = read_data(db_password, """
            SELECT c.title AS course,
                   a.title AS assessment,
                   t.attempt_no,
                   g.score,
                   a.max_score,
                   g.feedback,
                   g.graded_at,
                   CASE
                       WHEN g.score IS NULL THEN 'Pending'
                       WHEN g.score >= a.pass_score THEN 'Passed'
                       ELSE 'Failed'
                   END AS result
            FROM attempts t
            JOIN assessments a ON t.assessment_id = a.id
            JOIN courses c ON a.course_id = c.id
            LEFT JOIN grades g ON t.id = g.attempt_id
            WHERE t.student_id = %s
            ORDER BY t.submitted_at DESC
        """, (student_id,))

        show_table(
            data,
            "You have not submitted any assessments yet."
        )
