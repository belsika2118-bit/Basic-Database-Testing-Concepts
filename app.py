
from flask import Flask, render_template, request
import sqlite3

app = Flask(__name__)

DB_NAME = "studentdb.sqlite"


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    # Enable foreign key validation in SQLite
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def create_tables():

    conn = get_db()

    # Students table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL
        )
    """)

    # Courses table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            course_id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_name TEXT UNIQUE NOT NULL,
            fee REAL NOT NULL CHECK(fee >= 0)
        )
    """)

    # Enrollment table with Foreign Keys
    conn.execute("""
        CREATE TABLE IF NOT EXISTS enrollments (
            enrollment_id INTEGER PRIMARY KEY AUTOINCREMENT,

            student_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,

            enrollment_date TEXT DEFAULT CURRENT_DATE,

            FOREIGN KEY(student_id)
                REFERENCES students(student_id),

            FOREIGN KEY(course_id)
                REFERENCES courses(course_id),

            UNIQUE(student_id, course_id)
        )
    """)

    # Insert sample courses
    courses = [
        ("Python Programming", 5000),
        ("SQL Fundamentals", 3000),
        ("Software Testing", 4000),
        ("Java Programming", 6000)
    ]

    for course in courses:
        conn.execute("""
            INSERT OR IGNORE INTO courses
            (course_name, fee)
            VALUES (?, ?)
        """, course)

    conn.commit()
    conn.close()


@app.route("/", methods=["GET", "POST"])
def index():

    message = ""
    message_type = ""

    if request.method == "POST":

        action = request.form.get("action")

        conn = get_db()

        # Student Registration
        if action == "register":

            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip()

            if not name:
                message = "Student name is required!"
                message_type = "error"

            elif not email or "@" not in email or "." not in email:
                message = "Enter a valid email!"
                message_type = "error"

            else:
                try:
                    conn.execute("""
                        INSERT INTO students (name, email)
                        VALUES (?, ?)
                    """, (name, email))

                    conn.commit()

                    message = "Student registered successfully!"
                    message_type = "success"

                except sqlite3.IntegrityError:
                    message = "Email already exists!"
                    message_type = "error"

        # Student Enrollment
        elif action == "enroll":

            student_id = request.form.get("student_id")
            course_id = request.form.get("course_id")

            if not student_id or not course_id:
                message = "Select student and course!"
                message_type = "error"

            else:
                try:
                    conn.execute("""
                        INSERT INTO enrollments
                        (student_id, course_id)
                        VALUES (?, ?)
                    """, (student_id, course_id))

                    conn.commit()

                    message = "Enrollment successful!"
                    message_type = "success"

                except sqlite3.IntegrityError as e:

                    if "UNIQUE" in str(e).upper():
                        message = "Student already enrolled in this course!"

                    else:
                        message = "Invalid student or course ID!"

                    message_type = "error"

        conn.close()

    conn = get_db()

    students = conn.execute("""
        SELECT * FROM students ORDER BY student_id DESC
    """).fetchall()

    courses = conn.execute("""
        SELECT * FROM courses ORDER BY course_id
    """).fetchall()

    enrollments = conn.execute("""
        SELECT
            e.enrollment_id,
            s.name,
            s.email,
            c.course_name,
            c.fee,
            e.enrollment_date

        FROM enrollments e

        JOIN students s
            ON e.student_id = s.student_id

        JOIN courses c
            ON e.course_id = c.course_id

        ORDER BY e.enrollment_id DESC
    """).fetchall()

    conn.close()

    return render_template(
        "index.html",
        students=students,
        courses=courses,
        enrollments=enrollments,
        message=message,
        message_type=message_type
    )


if __name__ == "__main__":
    create_tables()
    app.run(debug=True)
