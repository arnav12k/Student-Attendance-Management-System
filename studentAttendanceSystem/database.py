"""
database.py
Handles all SQLite database operations for the
Student Attendance Management System.
"""

import sqlite3
from datetime import date

DB_NAME = "attendance.db"


def get_connection():
    """Create and return a new SQLite connection."""
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    """Create the students and attendance tables if they don't exist."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll_no TEXT NOT NULL UNIQUE,
            student_class TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            status TEXT NOT NULL CHECK (status IN ('Present', 'Absent')),
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
            UNIQUE (student_id, date)
        )
    """)

    conn.commit()
    conn.close()


# ---------------------------------------------------------------------
# STUDENT OPERATIONS
# ---------------------------------------------------------------------

def add_student(name, roll_no, student_class):
    """Insert a new student record. Returns (success, message)."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO students (name, roll_no, student_class) VALUES (?, ?, ?)",
            (name.strip(), roll_no.strip(), student_class.strip())
        )
        conn.commit()
        conn.close()
        return True, "Student added successfully."
    except sqlite3.IntegrityError:
        return False, "Roll number already exists. Please use a unique roll number."
    except Exception as e:
        return False, f"Error adding student: {e}"


def get_all_students():
    """Return a list of all students as tuples (id, name, roll_no, class)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, roll_no, student_class FROM students ORDER BY id")
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_student_by_id(student_id):
    """Return a single student record by id."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, name, roll_no, student_class FROM students WHERE id = ?",
        (student_id,)
    )
    row = cursor.fetchone()
    conn.close()
    return row


def delete_student(student_id):
    """Delete a student and their attendance records."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
    conn.commit()
    conn.close()


# ---------------------------------------------------------------------
# ATTENDANCE OPERATIONS
# ---------------------------------------------------------------------

def mark_attendance(student_id, status, attendance_date=None):
    """
    Mark attendance for a student on a given date (defaults to today).
    If a record for that student/date already exists, it is updated instead
    of creating a duplicate.
    Returns (success, message).
    """
    if attendance_date is None:
        attendance_date = date.today().isoformat()

    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id FROM attendance WHERE student_id = ? AND date = ?",
            (student_id, attendance_date)
        )
        existing = cursor.fetchone()

        if existing:
            cursor.execute(
                "UPDATE attendance SET status = ? WHERE id = ?",
                (status, existing[0])
            )
            message = "Attendance updated for this date."
        else:
            cursor.execute(
                "INSERT INTO attendance (student_id, date, status) VALUES (?, ?, ?)",
                (student_id, attendance_date, status)
            )
            message = "Attendance marked successfully."

        conn.commit()
        conn.close()
        return True, message
    except Exception as e:
        return False, f"Error marking attendance: {e}"


def get_attendance_records(student_id=None):
    """
    Return attendance records joined with student info.
    If student_id is given, filter to that student only.
    Each row: (record_id, name, roll_no, student_class, date, status)
    """
    conn = get_connection()
    cursor = conn.cursor()

    if student_id is None:
        cursor.execute("""
            SELECT a.id, s.name, s.roll_no, s.student_class, a.date, a.status
            FROM attendance a
            JOIN students s ON a.student_id = s.id
            ORDER BY a.date DESC, s.name
        """)
    else:
        cursor.execute("""
            SELECT a.id, s.name, s.roll_no, s.student_class, a.date, a.status
            FROM attendance a
            JOIN students s ON a.student_id = s.id
            WHERE a.student_id = ?
            ORDER BY a.date DESC
        """, (student_id,))

    rows = cursor.fetchall()
    conn.close()
    return rows


def calculate_percentage(student_id):
    """
    Calculate attendance percentage for a given student.
    Returns a dict: {total, present, absent, percentage}
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM attendance WHERE student_id = ?",
        (student_id,)
    )
    total = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM attendance WHERE student_id = ? AND status = 'Present'",
        (student_id,)
    )
    present = cursor.fetchone()[0]

    conn.close()

    absent = total - present
    percentage = (present / total * 100) if total > 0 else 0.0

    return {
        "total": total,
        "present": present,
        "absent": absent,
        "percentage": round(percentage, 2)
    }


def calculate_all_percentages():
    """
    Calculate attendance percentage for every student.
    Returns a list of tuples:
    (student_id, name, roll_no, student_class, total, present, absent, percentage)
    """
    students = get_all_students()
    results = []

    for student_id, name, roll_no, student_class in students:
        stats = calculate_percentage(student_id)
        results.append((
            student_id, name, roll_no, student_class,
            stats["total"], stats["present"], stats["absent"], stats["percentage"]
        ))

    return results