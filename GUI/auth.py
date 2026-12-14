import bcrypt
from contextlib import closing
from database import get_connection


def login(email, password, db_password):
    with closing(get_connection(db_password)) as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT id, name, email, password_hash, role
                FROM people
                WHERE email = %s
            """, (email,))

            user = cursor.fetchone()

    if user and user[3]:
        if bcrypt.checkpw(
            password.encode("utf-8"),
            user[3].encode("utf-8")
        ):
            return {
                "id": user[0],
                "name": user[1],
                "email": user[2],
                "role": user[4]
            }

    return None