import altair as alt
from styles import navigation
import streamlit as st
import pandas as pd
import psycopg2
import bcrypt
from contextlib import closing
from database import get_connection
from assessments import show_enrollments, show_assessments
from exams import show_questions, show_attempts, show_grades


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


def light_chart(chart):
    return (chart.configure(background="#FFFFFF", padding=15)
            .configure_view(stroke=None)
            .configure_axis(labelColor="#475569", titleColor="#475569", gridColor="#E2E8F0", domain=False, ticks=False)
            .configure_legend(labelColor="#334155"))


def show_dashboard(db_password):
    st.title("Dashboard")
    st.caption("Overview of the Examination and Assessment System")

    courses = read_data("SELECT id, title FROM courses ORDER BY title, id", db_password)
    course_names = dict(zip(courses["id"], courses["title"]))
    left, right = st.columns([3, 1], vertical_alignment="bottom")
    course_id = left.selectbox(
        "Filter by Course", [None] + list(course_names),
        format_func=lambda value: "All Courses" if value is None else course_names[value]
    )
    right.button("Refresh", use_container_width=True)

    # The button and filter rerun this function and reload data from PostgreSQL.
    selected = int(course_id) if course_id is not None else None
    condition = "" if selected is None else " WHERE a.course_id = %s"
    params = () if selected is None else (selected,)

    statistics = read_data("""
        SELECT COUNT(at.id) AS attempts,
               COALESCE(AVG(g.score), 0) AS average_score,
               COUNT(*) FILTER (WHERE g.score >= a.pass_score) AS passed,
               COUNT(*) FILTER (WHERE g.score < a.pass_score) AS failed,
               COUNT(*) FILTER (WHERE g.attempt_id IS NULL) AS pending
        FROM attempts at
        JOIN assessments a ON a.id = at.assessment_id
        LEFT JOIN grades g ON g.attempt_id = at.id
    """ + condition, db_password, params).iloc[0]

    if selected is None:
        students = read_data("SELECT COUNT(*) AS total FROM people WHERE role = 'student'", db_password)
    else:
        students = read_data("SELECT COUNT(DISTINCT student_id) AS total FROM enrollments WHERE course_id = %s", db_password, params)

    assessments = read_data("SELECT COUNT(*) AS total FROM assessments a" + condition, db_password, params)
    passed = int(statistics["passed"])
    failed = int(statistics["failed"])
    pending = int(statistics["pending"])
    graded = passed + failed
    pass_rate = passed / graded * 100 if graded else 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Students", int(students.iloc[0]["total"]))
    col2.metric("Total Courses", len(courses) if selected is None else 1)
    col3.metric("Total Assessments", int(assessments.iloc[0]["total"]))
    col4.metric("Total Attempts", int(statistics["attempts"]))

    st.subheader("Academic Performance")
    col1, col2, col3 = st.columns(3)
    col1.metric("Average Score", f'{float(statistics["average_score"]):.1f}' if graded else "—")
    col2.metric("Pass Rate", f"{pass_rate:.1f}%" if graded else "—")
    col3.metric("Awaiting Grading", pending)

    course_results = read_data("""
        SELECT c.title AS course,
               COUNT(at.id) AS attempts,
               COUNT(g.attempt_id) AS graded,
               ROUND(AVG(g.score), 1) AS average_score,
               ROUND(100.0 * COUNT(*) FILTER (WHERE g.score >= a.pass_score)
                     / NULLIF(COUNT(g.attempt_id), 0), 1) AS pass_rate
        FROM courses c
        LEFT JOIN assessments a ON a.course_id = c.id
        LEFT JOIN attempts at ON at.assessment_id = a.id
        LEFT JOIN grades g ON g.attempt_id = at.id
    """ + (" WHERE c.id = %s" if selected is not None else "") + """
        GROUP BY c.id, c.title
        ORDER BY average_score DESC NULLS LAST
    """, db_password, params)

    left, right = st.columns([1, 1.3])
    with left:
        st.subheader("Assessment Results")
        if passed + failed + pending:
            result_data = pd.DataFrame({
                "Result": ["Passed", "Failed", "Pending"],
                "Attempts": [passed, failed, pending]
            })
            chart = alt.Chart(result_data).mark_arc(innerRadius=65, outerRadius=100).encode(
                theta="Attempts:Q",
                color=alt.Color("Result:N", scale=alt.Scale(domain=["Passed", "Failed", "Pending"], range=["#16836B", "#D66A69", "#D8A54A"]), legend=alt.Legend(orient="bottom", title=None)),
                tooltip=["Result", "Attempts"]
            ).properties(height=260)
            st.altair_chart(light_chart(chart), use_container_width=True, theme=None)
            st.caption(f"{passed} passed · {failed} failed · {pending} pending")
        else:
            st.info("No attempts available.")

    with right:
        st.subheader("Average Score by Course")
        scores = course_results.dropna(subset=["average_score"]).copy()
        if not scores.empty:
            scores["average_score"] = scores["average_score"].astype(float)
            chart = alt.Chart(scores).mark_bar(color="#315C91", cornerRadiusEnd=5, size=24).encode(
                x=alt.X("average_score:Q", title="Average score"),
                y=alt.Y("course:N", sort="-x", title=None),
                tooltip=["course", "average_score"]
            ).properties(height=260)
            st.altair_chart(light_chart(chart), use_container_width=True, theme=None)
        else:
            st.info("No grades available.")

    st.subheader("Attempts by Date")
    daily = read_data("""
        SELECT at.submitted_at::date AS date, COUNT(*) AS attempts
        FROM attempts at
        JOIN assessments a ON a.id = at.assessment_id
    """ + condition + """
        GROUP BY at.submitted_at::date
        ORDER BY date
    """, db_password, params)
    if not daily.empty:
        daily["date"] = pd.to_datetime(daily["date"])
        chart = alt.Chart(daily).mark_line(color="#315C91", point=True).encode(
            x=alt.X("date:T", title="Submission date"),
            y=alt.Y("attempts:Q", title="Attempts"),
            tooltip=[alt.Tooltip("date:T", format="%Y-%m-%d"), "attempts:Q"]
        ).properties(height=240)
        st.altair_chart(light_chart(chart), use_container_width=True, theme=None)
    else:
        st.info("No submissions available.")

    st.divider()
    st.subheader("Course Performance")
    if not course_results.empty:
        st.dataframe(course_results, hide_index=True, use_container_width=True,
                     column_config={"pass_rate": st.column_config.NumberColumn("Pass Rate (%)", format="%.1f"),
                                    "average_score": st.column_config.NumberColumn("Average Score", format="%.1f")})
    else:
        st.info("No courses available.")

    st.divider()

    st.subheader("Recent Grades")

    recent_grades = read_data("""
        SELECT
            p.name AS student,
            c.title AS course,
            a.title AS assessment,
            g.score,
            a.max_score,
            g.feedback,
            CASE
                WHEN g.score >= a.pass_score
                THEN 'Passed'
                ELSE 'Failed'
            END AS result
        FROM grades g
        JOIN attempts at
            ON g.attempt_id = at.id
        JOIN people p
            ON at.student_id = p.id
        JOIN assessments a
            ON at.assessment_id = a.id
        JOIN courses c
            ON a.course_id = c.id
    """ + condition + """
        ORDER BY g.graded_at DESC, g.attempt_id DESC
        LIMIT 10
    """, db_password, params)

    st.dataframe(
        recent_grades,
        hide_index=True,
        use_container_width=True
    )


    st.divider()
    st.subheader("Recent Submissions")

    recent_submissions = read_data("""
        SELECT at.id AS attempt_id, p.name AS student,
               c.title AS course, a.title AS assessment,
               at.attempt_no, at.submitted_at,
               CASE WHEN g.attempt_id IS NULL THEN 'Pending'
                    WHEN g.score >= a.pass_score THEN 'Passed'
                    ELSE 'Failed' END AS result
        FROM attempts at
        JOIN people p ON p.id = at.student_id
        JOIN assessments a ON a.id = at.assessment_id
        JOIN courses c ON c.id = a.course_id
        LEFT JOIN grades g ON g.attempt_id = at.id
    """ + condition + """
        ORDER BY at.submitted_at DESC, at.id DESC
        LIMIT 10
    """, db_password, params)

    st.dataframe(recent_submissions, hide_index=True)


def show_courses(db_password):
    st.header("Course Management")

    courses = read_data(
        "SELECT * FROM courses ORDER BY id",
        db_password
    )

    st.dataframe(courses, hide_index=True)

    create, update, delete = st.tabs([
        "Add Course",
        "Update Course",
        "Delete Course"
    ])

    with create:
        with st.form("add_course"):
            code = st.text_input("Course Code")
            title = st.text_input("Course Title")

            if st.form_submit_button("Add Course"):
                if code.strip() and title.strip():
                    execute_query("""
                        INSERT INTO courses (code, title)
                        VALUES (%s, %s)
                    """, db_password, (
                        code.strip(),
                        title.strip()
                    ))

                    success("Course added successfully!")
                else:
                    st.warning("Please fill in all fields.")

    with update:
        if not courses.empty:
            course_id = st.selectbox(
                "Select Course ID",
                courses["id"].tolist(),
                key="update_course"
            )

            selected = courses[
                courses["id"] == course_id
            ].iloc[0]

            with st.form(f"update_course_{course_id}"):
                code = st.text_input(
                    "Course Code",
                    value=selected["code"]
                )

                title = st.text_input(
                    "Course Title",
                    value=selected["title"]
                )

                if st.form_submit_button("Update Course"):
                    if code.strip() and title.strip():
                        count = execute_query("""
                            UPDATE courses
                            SET code = %s, title = %s
                            WHERE id = %s
                        """, db_password, (
                            code.strip(),
                            title.strip(),
                            int(course_id)
                        ))

                        if count:
                            success("Course updated successfully!")
                        else:
                            st.warning("Course not found.")
                    else:
                        st.warning("Please fill in all fields.")

    with delete:
        if not courses.empty:
            course_id = st.selectbox(
                "Select Course ID",
                courses["id"].tolist(),
                key="delete_course"
            )

            confirm = st.checkbox(
                "Confirm deletion",
                key=f"confirm_course_{course_id}"
            )

            if st.button("Delete Course"):
                if confirm:
                    count = execute_query("""
                        DELETE FROM courses
                        WHERE id = %s
                        AND NOT EXISTS (
                            SELECT 1 FROM enrollments
                            WHERE course_id = courses.id
                        )
                        AND NOT EXISTS (
                            SELECT 1 FROM assessments
                            WHERE course_id = courses.id
                        )
                    """, db_password, (int(course_id),))

                    if count:
                        success("Course deleted successfully!")
                    else:
                        st.warning("Cannot delete this course.")
                else:
                    st.warning("Please confirm deletion.")


def show_students(db_password):
    st.header("Student Management")

    students = read_data("""
        SELECT id, name, email, role
        FROM people
        WHERE role = 'student'
        ORDER BY id
    """, db_password)

    st.dataframe(students, hide_index=True)

    create, update, delete = st.tabs([
        "Add Student",
        "Update Student",
        "Delete Student"
    ])

    with create:
        with st.form("add_student"):
            name = st.text_input("Student Name")
            email = st.text_input("Email")
            password = st.text_input(
                "Password",
                type="password"
            )

            if st.form_submit_button("Add Student"):
                if not name.strip() or not email.strip() or not password:
                    st.warning("Please fill in all fields.")

                elif "@" not in email:
                    st.warning("Please enter a valid email.")

                elif len(password) < 8:
                    st.warning("Password must contain at least 8 characters.")

                elif len(password.encode("utf-8")) > 72:
                    st.warning("Password is too long.")

                else:
                    password_hash = bcrypt.hashpw(
                        password.encode("utf-8"),
                        bcrypt.gensalt()
                    ).decode("utf-8")

                    execute_query("""
                        INSERT INTO people
                        (name, email, password_hash, role)
                        VALUES (%s, %s, %s, 'student')
                    """, db_password, (
                        name.strip(),
                        email.strip().lower(),
                        password_hash
                    ))

                    success("Student added successfully!")

    with update:
        if not students.empty:
            student_id = st.selectbox(
                "Select Student ID",
                students["id"].tolist(),
                key="update_student"
            )

            selected = students[
                students["id"] == student_id
            ].iloc[0]

            with st.form(f"update_student_{student_id}"):
                name = st.text_input(
                    "Student Name",
                    value=selected["name"]
                )

                email = st.text_input(
                    "Email",
                    value=selected["email"]
                )

                if st.form_submit_button("Update Student"):
                    if not name.strip() or not email.strip():
                        st.warning("Please fill in all fields.")

                    elif "@" not in email:
                        st.warning("Please enter a valid email.")

                    else:
                        count = execute_query("""
                            UPDATE people
                            SET name = %s, email = %s
                            WHERE id = %s
                            AND role = 'student'
                        """, db_password, (
                            name.strip(),
                            email.strip().lower(),
                            int(student_id)
                        ))

                        if count:
                            success("Student updated successfully!")
                        else:
                            st.warning("Student not found.")

    with delete:
        if not students.empty:
            student_id = st.selectbox(
                "Select Student ID",
                students["id"].tolist(),
                key="delete_student"
            )

            confirm = st.checkbox(
                "Confirm deletion",
                key=f"confirm_student_{student_id}"
            )

            if st.button("Delete Student"):
                if confirm:
                    count = execute_query("""
                        DELETE FROM people
                        WHERE id = %s
                        AND role = 'student'
                        AND NOT EXISTS (
                            SELECT 1 FROM enrollments
                            WHERE student_id = people.id
                        )
                        AND NOT EXISTS (
                            SELECT 1 FROM attempts
                            WHERE student_id = people.id
                        )
                        AND NOT EXISTS (
                            SELECT 1 FROM grades
                            WHERE grader_id = people.id
                        )
                    """, db_password, (int(student_id),))

                    if count:
                        success("Student deleted successfully!")
                    else:
                        st.warning(
                            "Cannot delete a student with related records."
                        )
                else:
                    st.warning("Please confirm deletion.")


def show_admin(db_password):
    user = st.session_state.get("user")

    if not user or user["role"] != "admin":
        st.error("Access denied.")
        return

    st.caption("ADMINISTRATION / ACADEMIC PORTAL")

    menu = navigation(
        [
            "Dashboard",
            "Students",
            "Courses",
            "Enrollments",
            "Assessments",
            "Questions",
            "Attempts",
            "Grades"
        ],
        key="admin_navigation"
    )

    if "notice" in st.session_state:
        st.success(st.session_state.pop("notice"))

    try:
        if menu == "Dashboard":
            show_dashboard(db_password)

        elif menu == "Courses":
            show_courses(db_password)

        elif menu == "Students":
            show_students(db_password)

        elif menu == "Enrollments":
            show_enrollments(db_password)

        elif menu == "Assessments":
            show_assessments(db_password)

        elif menu == "Questions":
            show_questions(db_password)

        elif menu == "Attempts":
            show_attempts(db_password)

        elif menu == "Grades":
            show_grades(db_password)

    except psycopg2.IntegrityError:
        st.error(
            "Operation failed. Check duplicate or related records."
        )

    except psycopg2.OperationalError:
        st.error("Database is unavailable.")

    except psycopg2.Error:
        st.error("Database operation failed.")
