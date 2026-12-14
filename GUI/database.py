import psycopg2
from getpass import getpass


def get_connection(password):
    return psycopg2.connect(
        host="localhost",
        port=5432,
        database="examination_project",
        user="postgres",
        password=password
    )


if __name__ == "__main__":
    password = getpass("PostgreSQL password: ")

    try:
        conn = get_connection(password)
        print("Database connected successfully!")
        conn.close()

    except psycopg2.Error as e:
        print("Database connection error:", e)