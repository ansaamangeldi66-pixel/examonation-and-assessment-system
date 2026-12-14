
import os
import streamlit as st
import psycopg2
from auth import login
from admin import show_admin
from student import show_student
from styles import apply_styles

st.set_page_config(
    page_title="Examination and Assessment System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_styles()

if "user" not in st.session_state:
    st.session_state.user = None

db_password = os.environ.get("DB_PASSWORD")

if not db_password:
    st.error("Database password is not configured.")
    st.stop()

if st.session_state.user is None:

    st.markdown(
        '<style>[data-testid="stSidebar"] {display: none;}</style>',
        unsafe_allow_html=True
    )

    left, center, right = st.columns([1, 1.5, 1])

    with center:

        st.markdown("""
<div style="text-align:center; padding:40px 0 25px;">
<div style="font-size:48px;">🎓</div>
<div style="font-size:12px; letter-spacing:3px; color:#64748B; margin-top:15px;">
ACADEMIC PORTAL
</div>
<div style="font-size:30px; font-weight:700; color:#142743; margin-top:12px;">
Examination &amp; Assessment
</div>
<div style="font-size:15px; color:#64748B; margin-top:12px;">
Welcome to your academic portal.
</div>
</div>
""", unsafe_allow_html=True)

        with st.form("login_form"):

            st.subheader("Sign in")

            st.caption(
                "Enter your credentials to access your account."
            )

            email = st.text_input(
                "Email address",
                placeholder="Enter your email"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password"
            )

            submitted = st.form_submit_button(
                "Sign in",
                use_container_width=True
            )

        if submitted:

            if not email.strip() or not password:
                st.warning("Please fill in all fields.")

            elif len(password.encode("utf-8")) > 72:
                st.error("Password is too long.")

            else:
                try:
                    user = login(
                        email.strip().lower(),
                        password,
                        db_password
                    )

                    if user and user["role"] in ("admin", "student"):
                        st.session_state.user = user
                        st.rerun()

                    else:
                        st.error("Invalid email or password.")

                except psycopg2.Error:
                    st.error("Database connection error.")

        st.markdown(
            '<div style="text-align:center; color:#64748B; font-size:12px; padding-top:25px;">Academic Examination Portal · 2026</div>',
            unsafe_allow_html=True
        )

else:

    user = st.session_state.user

    st.sidebar.markdown("""
<div class="portal-brand">ACADEMIC PORTAL</div>
<div class="portal-name">Examination &amp; Assessment</div>
""", unsafe_allow_html=True)

    st.sidebar.divider()

    st.sidebar.subheader(user["name"])

    if user["role"] == "admin":
        st.sidebar.caption("Administrator")
    else:
        st.sidebar.caption("Student")

    if st.sidebar.button(
        "Sign out",
        use_container_width=True
    ):
        st.session_state.user = None
        st.session_state.pop("notice", None)
        st.rerun()

    st.sidebar.divider()

    if user["role"] == "admin":
        show_admin(db_password)

    elif user["role"] == "student":
        show_student(db_password, user)

    else:
        st.error("Access denied.")