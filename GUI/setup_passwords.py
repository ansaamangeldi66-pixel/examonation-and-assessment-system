import bcrypt
from getpass import getpass
from database import get_connection

password = getpass("PostgreSQL password: ")

conn = get_connection(password)
cursor = conn.cursor()

admin_hash = bcrypt.hashpw(
    b"Admin123!",
    bcrypt.gensalt()
).decode("utf-8")

student_hash = bcrypt.hashpw(
    b"Student123!",
    bcrypt.gensalt()
).decode("utf-8")

cursor.execute("""
    UPDATE people
    SET password_hash = %s
    WHERE role = 'admin'
    AND password_hash IS NULL
""", (admin_hash,))

cursor.execute("""
    UPDATE people
    SET password_hash = %s
    WHERE role = 'student'
    AND password_hash IS NULL
""", (student_hash,))

conn.commit()
cursor.close()
conn.close()

print("Passwords created successfully!")
