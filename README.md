# StudentDB - Database Testing Demo

StudentDB is a small Flask and SQLite application for learning and practicing basic database testing concepts. It provides a browser interface for registering students, viewing courses, creating enrollments, and testing constraints and relationships.

## Features

- Register students with a name and email address
- Prevent duplicate email addresses
- Store and display four predefined courses
- Enroll students in courses
- Prevent duplicate student-course enrollments
- Demonstrate SQLite primary keys, foreign keys, unique constraints, `NOT NULL`, and `CHECK`
- View students, courses, and enrollment records in the web interface

## Technology Stack

- Python
- Flask
- SQLite
- HTML and CSS

## Project Structure

```text
StudentDB/
|-- app.py
|-- requirements.txt
|-- studentdb.sqlite
`-- templates/
    `-- index.html
```

`studentdb.sqlite` is created automatically the first time the application runs.

## Prerequisites

- Python 3.8 or newer
- A terminal or command prompt

## Installation and Setup

1. Open a terminal in the `StudentDB` project folder.

2. Create a virtual environment:

   ```powershell
   python -m venv .venv
   ```

3. Activate the virtual environment:

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

   If script execution is disabled, activate the environment with Command Prompt instead:

   ```bat
   .venv\Scripts\activate.bat
   ```

4. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

## Running the Application

Start the application with:

```powershell
python app.py
```

Open <http://127.0.0.1:5000> in a browser.

Flask runs in debug mode, so the server automatically reloads after source changes and returns detailed error messages.

## Database Schema

### `students`

| Column | Type | Constraint |
|---|---|---|
| `student_id` | INTEGER | Primary key, auto-increment |
| `name` | TEXT | Not null |
| `email` | TEXT | Unique, not null |

### `courses`

| Column | Type | Constraint |
|---|---|---|
| `course_id` | INTEGER | Primary key, auto-increment |
| `course_name` | TEXT | Unique, not null |
| `fee` | REAL | Not null, must be zero or greater |

The application inserts these initial courses:

- Python Programming - Rs. 5000
- SQL Fundamentals - Rs. 3000
- Software Testing - Rs. 4000
- Java Programming - Rs. 6000

### `enrollments`

| Column | Type | Constraint |
|---|---|---|
| `enrollment_id` | INTEGER | Primary key, auto-increment |
| `student_id` | INTEGER | Foreign key referencing `students.student_id`, not null |
| `course_id` | INTEGER | Foreign key referencing `courses.course_id`, not null |
| `enrollment_date` | TEXT | Defaults to the current date |

Each student can enroll in the same course only once because the table enforces a unique combination of `student_id` and `course_id`.

## Manual Database Test Cases

| Test | Action | Expected Result |
|---|---|---|
| Student registration | Enter a name and valid email | A new student appears in the Students table |
| Required student name | Submit an empty name | The registration is rejected |
| Invalid email | Enter text without `@` and `.` | The application displays a validation error |
| Duplicate email | Register the same email twice | The application displays "Email already exists!" |
| Successful enrollment | Select a student and course | A new record appears in Enrollment Records |
| Duplicate enrollment | Enroll the same student in the same course again | The application displays "Student already enrolled in this course!" |
| Missing selections | Submit enrollment without both selections | The application asks the user to select a student and course |
| Foreign key protection | Use a nonexistent student or course ID through the database | The foreign key constraint rejects the record |

## Inspecting the SQLite Database

You can inspect `studentdb.sqlite` using SQLite-compatible tools such as DB Browser for SQLite or the SQLite command-line shell.

Example SQL checks:

```sql
-- View all students
SELECT * FROM students;

-- View all courses
SELECT * FROM courses;

-- View complete enrollment records
SELECT s.name, s.email, c.course_name, c.fee, e.enrollment_date
FROM enrollments e
JOIN students s ON e.student_id = s.student_id
JOIN courses c ON e.course_id = c.course_id;

-- Find duplicate student-course enrollments
SELECT student_id, course_id, COUNT(*)
FROM enrollments
GROUP BY student_id, course_id
HAVING COUNT(*) > 1;
```
