import streamlit as st
import pandas as pd
from datetime import date
from contextlib import closing
from database import get_connection


def read_data(query, db_password, params=()):
    with closing(get_connection(db_password)) as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, params)
            rows = cursor.fetchall()
            columns = [col[0] for col in cursor.description]

    return pd.DataFrame(rows, columns=columns)


def execute_query(query, db_password, params=()):
    with closing(get_connection(db_password)) as conn:
        with conn:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                return cursor.rowcount


def success(message):
    st.session_state.notice = message
    st.rerun()


def is_admin():
    user = st.session_state.get("user")

    if not user or user["role"] != "admin":
        st.error("Access denied.")
        return False

    return True


def show_enrollments(db_password):
    if not is_admin():
        return

    st.header("Enrollment Management")

    enrollments = read_data("""
        SELECT
            e.student_id,
            p.name AS student,
            e.course_id,
            c.title AS course
        FROM enrollments e
        JOIN people p ON e.student_id = p.id
        JOIN courses c ON e.course_id = c.id
        ORDER BY p.name, c.title
    """, db_password)

    st.dataframe(enrollments, hide_index=True)

    students = read_data("""
        SELECT id, name
        FROM people
        WHERE role = 'student'
        ORDER BY id
    """, db_password)

    courses = read_data("""
        SELECT id, title
        FROM courses
        ORDER BY id
    """, db_password)

    student_options = {
        int(row.id): f"{row.id} - {row.name}"
        for row in students.itertuples()
    }

    course_options = {
        int(row.id): f"{row.id} - {row.title}"
        for row in courses.itertuples()
    }

    add, delete = st.tabs([
        "Add Enrollment",
        "Delete Enrollment"
    ])

    with add:
        if students.empty or courses.empty:
            st.warning("No students or courses available.")

        else:
            with st.form("add_enrollment"):
                student_id = st.selectbox(
                    "Select Student",
                    list(student_options),
                    format_func=lambda x: student_options[x]
                )

                course_id = st.selectbox(
                    "Select Course",
                    list(course_options),
                    format_func=lambda x: course_options[x]
                )

                if st.form_submit_button("Enroll Student"):
                    count = execute_query("""
                        INSERT INTO enrollments
                        (course_id, student_id)
                        VALUES (%s, %s)
                        ON CONFLICT DO NOTHING
                    """, db_password, (
                        course_id,
                        student_id
                    ))

                    if count:
                        success("Student enrolled successfully!")
                    else:
                        st.warning(
                            "Student is already enrolled in this course."
                        )

    with delete:
        if enrollments.empty:
            st.info("No enrollments available.")

        else:
            options = {
                (int(row.course_id), int(row.student_id)):
                f"{row.student} - {row.course}"
                for row in enrollments.itertuples()
            }

            selected = st.selectbox(
                "Select Enrollment",
                list(options),
                format_func=lambda x: options[x]
            )

            confirm = st.checkbox(
                "Confirm deletion",
                key=f"confirm_enrollment_{selected}"
            )

            if st.button("Delete Enrollment"):
                if confirm:
                    count = execute_query("""
                        DELETE FROM enrollments
                        WHERE course_id = %s
                        AND student_id = %s
                        AND NOT EXISTS (
                            SELECT 1
                            FROM attempts a
                            JOIN assessments ass
                            ON a.assessment_id = ass.id
                            WHERE a.student_id = enrollments.student_id
                            AND ass.course_id = enrollments.course_id
                        )
                    """, db_password, selected)

                    if count:
                        success("Enrollment deleted successfully!")
                    else:
                        st.warning(
                            "Cannot delete an enrollment with related attempts."
                        )
                else:
                    st.warning("Please confirm deletion.")


def show_assessments(db_password):
    if not is_admin():
        return

    st.header("Assessment Management")

    assessments = read_data("""
        SELECT
            a.id,
            a.course_id,
            c.title AS course,
            a.title,
            a.kind,
            a.scheduled_on,
            a.max_score,
            a.pass_score,
            a.instructions
        FROM assessments a
        JOIN courses c ON a.course_id = c.id
        ORDER BY a.id
    """, db_password)

    st.dataframe(assessments, hide_index=True)

    courses = read_data("""
        SELECT id, title
        FROM courses
        ORDER BY id
    """, db_password)

    course_options = {
        int(row.id): f"{row.id} - {row.title}"
        for row in courses.itertuples()
    }

    kinds = ["quiz", "midterm", "final"]

    add, update, delete = st.tabs([
        "Add Assessment",
        "Update Assessment",
        "Delete Assessment"
    ])

    with add:
        if courses.empty:
            st.warning("No courses available.")

        else:
            with st.form("add_assessment"):
                course_id = st.selectbox(
                    "Course",
                    list(course_options),
                    format_func=lambda x: course_options[x]
                )

                title = st.text_input("Assessment Title")

                kind = st.selectbox("Assessment Type", kinds)

                scheduled_on = st.date_input(
                    "Scheduled Date",
                    value=date.today()
                )

                max_score = st.number_input(
                    "Maximum Score",
                    min_value=1,
                    max_value=1000,
                    value=100
                )

                pass_score = st.number_input(
                    "Passing Score",
                    min_value=1,
                    max_value=1000,
                    value=50
                )

                instructions = st.text_area("Instructions")

                if st.form_submit_button("Add Assessment"):
                    if not title.strip():
                        st.warning("Please enter a title.")

                    elif pass_score > max_score:
                        st.warning(
                            "Passing score cannot exceed maximum score."
                        )

                    else:
                        execute_query("""
                            INSERT INTO assessments
                            (course_id, title, kind,
                             scheduled_on, max_score,
                             pass_score, instructions)
                            VALUES (%s, %s, %s, %s, %s, %s, %s)
                        """, db_password, (
                            course_id,
                            title.strip(),
                            kind,
                            scheduled_on,
                            max_score,
                            pass_score,
                            instructions.strip() or None
                        ))

                        success("Assessment added successfully!")

    with update:
        if not assessments.empty:
            assessment_id = st.selectbox(
                "Select Assessment ID",
                assessments["id"].tolist(),
                key="update_assessment"
            )

            selected = assessments[
                assessments["id"] == assessment_id
            ].iloc[0]

            with st.form(f"update_assessment_{assessment_id}"):
                title = st.text_input(
                    "Assessment Title",
                    value=selected["title"]
                )

                kind = st.selectbox(
                    "Assessment Type",
                    kinds,
                    index=kinds.index(selected["kind"])
                )

                scheduled_on = st.date_input(
                    "Scheduled Date",
                    value=selected["scheduled_on"]
                )

                max_score = st.number_input(
                    "Maximum Score",
                    min_value=1,
                    max_value=1000,
                    value=int(selected["max_score"])
                )

                pass_score = st.number_input(
                    "Passing Score",
                    min_value=1,
                    max_value=1000,
                    value=int(selected["pass_score"])
                )

                instructions = st.text_area(
                    "Instructions",
                    value=(
                        ""
                        if pd.isna(selected["instructions"])
                        else selected["instructions"]
                    )
                )

                if st.form_submit_button("Update Assessment"):
                    if not title.strip():
                        st.warning("Please enter a title.")

                    elif pass_score > max_score:
                        st.warning(
                            "Passing score cannot exceed maximum score."
                        )

                    else:
                        count = execute_query("""
                            UPDATE assessments
                            SET title = %s,
                                kind = %s,
                                scheduled_on = %s,
                                max_score = %s,
                                pass_score = %s,
                                instructions = %s
                            WHERE id = %s
                            AND NOT EXISTS (
                                SELECT 1 FROM attempts
                                WHERE assessment_id = assessments.id
                            )
                        """, db_password, (
                            title.strip(),
                            kind,
                            scheduled_on,
                            max_score,
                            pass_score,
                            instructions.strip() or None,
                            int(assessment_id)
                        ))

                        if count:
                            success("Assessment updated successfully!")
                        else:
                            st.warning(
                                "Cannot update an assessment with submitted attempts."
                            )

    with delete:
        if not assessments.empty:
            assessment_id = st.selectbox(
                "Select Assessment ID",
                assessments["id"].tolist(),
                key="delete_assessment"
            )

            confirm = st.checkbox(
                "Confirm deletion",
                key=f"confirm_assessment_{assessment_id}"
            )

            if st.button("Delete Assessment"):
                if confirm:
                    count = execute_query("""
                        DELETE FROM assessments
                        WHERE id = %s
                        AND NOT EXISTS (
                            SELECT 1 FROM attempts
                            WHERE assessment_id = assessments.id
                        )
                        AND NOT EXISTS (
                            SELECT 1 FROM questions
                            WHERE assessment_id = assessments.id
                        )
                    """, db_password, (
                        int(assessment_id),
                    ))

                    if count:
                        success("Assessment deleted successfully!")
                    else:
                        st.warning(
                            "Cannot delete an assessment with related records."
                        )
                else:
                    st.warning("Please confirm deletion.")
