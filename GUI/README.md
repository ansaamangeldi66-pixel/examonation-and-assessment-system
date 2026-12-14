# Examination and Assessment System

## Project Description

The Examination and Assessment System is a web application
for managing students, courses, assessments, submissions,
and academic results.

## Technologies

- Python
- PostgreSQL
- Streamlit
- Psycopg2
- Pandas
- Altair
- Bcrypt

## Administrator Panel

- Dashboard
- Student Management
- Course Management
- Enrollment Management
- Assessment Management
- Question Management
- Attempt Management
- Grade Management

## Student Panel

- Dashboard
- My Courses
- My Assessments
- Take Assessment
- My Grades

## Dashboard

The administrator dashboard includes:

- 7 KPI cards
- 3 analytical charts
- Course Performance table
- Recent Grades table
- Recent Submissions table
- Course filter
- Refresh button

## Installation and Setup

1. Install Python and PostgreSQL.
2. Restore the provided PostgreSQL database backup.
3. Make sure the database name is examination_project.
4. Open the GUI folder in the terminal.
5. Install the required libraries:

   python -m pip install -r requirements.txt

6. Set the PostgreSQL password in PowerShell:

   $env:DB_PASSWORD = "your_postgresql_password"

7. Run the application:

   python -m streamlit run app.py --server.port 8502 --theme.base light

8. Open the application in your browser:

   http://localhost:8502

## Database Configuration

- Host: localhost
- Port: 5432
- Database: examination_project
- User: postgres

## Security

The application uses bcrypt password hashing,
parameterized SQL queries, input validation,
and role-based access control.

## Project Purpose

This application was developed as a university
final project for the PostgreSQL course.

2026