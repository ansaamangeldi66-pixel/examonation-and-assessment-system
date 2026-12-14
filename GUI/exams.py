import streamlit as st
import pandas as pd
from assessments import read_data, execute_query, success, is_admin


def show_questions(db_password):
    if not is_admin():
        return

    st.header("Question Management")

    questions = read_data("""
        SELECT q.id, q.assessment_id,
               a.title AS assessment,
               q.position, q.prompt
        FROM questions q
        JOIN assessments a ON q.assessment_id = a.id
        ORDER BY q.assessment_id, q.position
    """, db_password)

    st.dataframe(questions, hide_index=True)

    assessments = read_data("""
        SELECT id, title
        FROM assessments
        ORDER BY id
    """, db_password)

    options = {
        int(row.id): f"{row.id} - {row.title}"
        for row in assessments.itertuples()
    }

    add, update, delete = st.tabs([
        "Add Question",
        "Update Question",
        "Delete Question"
    ])

    with add:
        if assessments.empty:
            st.warning("No assessments available.")

        else:
            with st.form("add_question"):
                assessment_id = st.selectbox(
                    "Assessment",
                    list(options),
                    format_func=lambda x: options[x]
                )

                position = st.number_input(
                    "Question Position",
                    min_value=1,
                    value=1
                )

                prompt = st.text_area("Question Text")

                if st.form_submit_button("Add Question"):
                    if not prompt.strip():
                        st.warning("Enter question text.")

                    else:
                        count = execute_query("""
                            INSERT INTO questions
                            (assessment_id, position, prompt)
                            SELECT %s, %s, %s
                            WHERE NOT EXISTS (
                                SELECT 1 FROM attempts
                                WHERE assessment_id = %s
                            )
                        """, db_password, (
                            assessment_id,
                            position,
                            prompt.strip(),
                            assessment_id
                        ))

                        if count:
                            success("Question added successfully!")
                        else:
                            st.warning(
                                "This assessment already has attempts."
                            )

    with update:
        if not questions.empty:
            question_id = st.selectbox(
                "Select Question ID",
                questions["id"].tolist(),
                key="update_question"
            )

            selected = questions[
                questions["id"] == question_id
            ].iloc[0]

            with st.form(f"update_question_{question_id}"):
                position = st.number_input(
                    "Question Position",
                    min_value=1,
                    value=int(selected["position"])
                )

                prompt = st.text_area(
                    "Question Text",
                    value=selected["prompt"]
                )

                if st.form_submit_button("Update Question"):
                    if not prompt.strip():
                        st.warning("Enter question text.")

                    else:
                        count = execute_query("""
                            UPDATE questions
                            SET position = %s, prompt = %s
                            WHERE id = %s
                            AND NOT EXISTS (
                                SELECT 1 FROM attempts
                                WHERE assessment_id =
                                questions.assessment_id
                            )
                        """, db_password, (
                            position,
                            prompt.strip(),
                            int(question_id)
                        ))

                        if count:
                            success("Question updated successfully!")
                        else:
                            st.warning(
                                "This assessment already has attempts."
                            )

    with delete:
        if not questions.empty:
            question_id = st.selectbox(
                "Select Question ID",
                questions["id"].tolist(),
                key="delete_question"
            )

            confirm = st.checkbox(
                "Confirm deletion",
                key=f"delete_question_confirm_{question_id}"
            )

            if st.button("Delete Question"):
                if confirm:
                    count = execute_query("""
                        DELETE FROM questions
                        WHERE id = %s
                        AND NOT EXISTS (
                            SELECT 1 FROM attempts
                            WHERE assessment_id =
                            questions.assessment_id
                        )
                    """, db_password, (
                        int(question_id),
                    ))

                    if count:
                        success("Question deleted successfully!")
                    else:
                        st.warning(
                            "This assessment already has attempts."
                        )
                else:
                    st.warning("Please confirm deletion.")


def show_attempts(db_password):
    if not is_admin():
        return

    st.header("Attempt Management")

    attempts = read_data("""
        SELECT
            at.id,
            p.name AS student,
            c.title AS course,
            a.title AS assessment,
            at.attempt_no,
            at.submitted_at,
            at.response,
            g.score
        FROM attempts at
        JOIN people p ON at.student_id = p.id
        JOIN assessments a ON at.assessment_id = a.id
        JOIN courses c ON a.course_id = c.id
        LEFT JOIN grades g ON at.id = g.attempt_id
        ORDER BY at.submitted_at DESC
    """, db_password)

    st.metric("Total Attempts", len(attempts))

    if attempts.empty:
        st.info("No attempts available.")
        return

    students = ["All"] + sorted(
        attempts["student"].unique().tolist()
    )

    selected_student = st.selectbox(
        "Filter by Student",
        students
    )

    filtered = attempts

    if selected_student != "All":
        filtered = attempts[
            attempts["student"] == selected_student
        ]

    st.dataframe(filtered, hide_index=True)

    if not filtered.empty:
        attempt_id = st.selectbox(
            "Select Attempt ID",
            filtered["id"].tolist()
        )

        selected = filtered[
            filtered["id"] == attempt_id
        ].iloc[0]

        st.subheader("Student Response")

        st.write("Student:", selected["student"])
        st.write("Assessment:", selected["assessment"])
        st.write("Attempt:", selected["attempt_no"])
        st.text(selected["response"])


def show_grades(db_password):
    if not is_admin():
        return

    st.header("Grade Management")

    grades = read_data("""
        SELECT
            g.attempt_id,
            p.name AS student,
            a.title AS assessment,
            g.score,
            a.max_score,
            g.feedback,
            g.graded_at,
            CASE
                WHEN g.score >= a.pass_score
                THEN 'Passed'
                ELSE 'Failed'
            END AS result
        FROM grades g
        JOIN attempts at ON g.attempt_id = at.id
        JOIN people p ON at.student_id = p.id
        JOIN assessments a ON at.assessment_id = a.id
        ORDER BY g.attempt_id
    """, db_password)

    st.dataframe(grades, hide_index=True)

    admins = read_data("""
        SELECT id
        FROM people
        WHERE role = 'admin'
        AND email = %s
    """, db_password, (
        st.session_state.user["email"],
    ))

    if admins.empty:
        st.error("Administrator not found.")
        return

    grader_id = int(admins.iloc[0]["id"])

    ungraded = read_data("""
        SELECT
            at.id,
            p.name AS student,
            a.title AS assessment,
            a.max_score
        FROM attempts at
        JOIN people p ON at.student_id = p.id
        JOIN assessments a ON at.assessment_id = a.id
        LEFT JOIN grades g ON at.id = g.attempt_id
        WHERE g.attempt_id IS NULL
        ORDER BY at.id
    """, db_password)

    add, update, delete = st.tabs([
        "Add Grade",
        "Update Grade",
        "Delete Grade"
    ])

    with add:
        if ungraded.empty:
            st.info("All attempts have been graded.")

        else:
            options = {
                int(row.id):
                f"{row.id} - {row.student} - {row.assessment}"
                for row in ungraded.itertuples()
            }

            attempt_id = st.selectbox(
                "Select Attempt",
                list(options),
                format_func=lambda x: options[x]
            )

            selected = ungraded[
                ungraded["id"] == attempt_id
            ].iloc[0]

            with st.form(f"add_grade_{attempt_id}"):
                score = st.number_input(
                    "Score",
                    min_value=0,
                    max_value=int(selected["max_score"]),
                    value=0
                )

                feedback = st.text_area("Feedback")

                if st.form_submit_button("Add Grade"):
                    execute_query("""
                        INSERT INTO grades
                        (attempt_id, grader_id, score, feedback)
                        VALUES (%s, %s, %s, %s)
                    """, db_password, (
                        attempt_id,
                        grader_id,
                        score,
                        feedback.strip() or None
                    ))

                    success("Grade added successfully!")

    with update:
        if not grades.empty:
            attempt_id = st.selectbox(
                "Select Attempt ID",
                grades["attempt_id"].tolist(),
                key="update_grade"
            )

            selected = grades[
                grades["attempt_id"] == attempt_id
            ].iloc[0]

            with st.form(f"update_grade_{attempt_id}"):
                score = st.number_input(
                    "Score",
                    min_value=0,
                    max_value=int(selected["max_score"]),
                    value=int(selected["score"])
                )

                feedback = st.text_area(
                    "Feedback",
                    value=(
                        ""
                        if pd.isna(selected["feedback"])
                        else selected["feedback"]
                    )
                )

                if st.form_submit_button("Update Grade"):
                    execute_query("""
                        UPDATE grades
                        SET score = %s,
                            feedback = %s,
                            grader_id = %s,
                            graded_at = NOW()
                        WHERE attempt_id = %s
                    """, db_password, (
                        score,
                        feedback.strip() or None,
                        grader_id,
                        int(attempt_id)
                    ))

                    success("Grade updated successfully!")

    with delete:
        if not grades.empty:
            attempt_id = st.selectbox(
                "Select Attempt ID",
                grades["attempt_id"].tolist(),
                key="delete_grade"
            )

            confirm = st.checkbox(
                "Confirm deletion",
                key=f"delete_grade_confirm_{attempt_id}"
            )

            if st.button("Delete Grade"):
                if confirm:
                    execute_query("""
                        DELETE FROM grades
                        WHERE attempt_id = %s
                    """, db_password, (
                        int(attempt_id),
                    ))

                    success("Grade deleted successfully!")
                else:
                    st.warning("Please confirm deletion.")
