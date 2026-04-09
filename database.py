# =============================================================================
# database.py — SQLite database setup and all CRUD operations
# =============================================================================

import sqlite3
import os

DB_PATH = "attendance_tracker.db"


def get_connection():
    """Return a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row          # rows behave like dicts
    return conn


def initialize_database():
    """
    Create all required tables if they do not already exist.
    Tables:
        users           — authentication credentials
        attendance      — daily attendance records
        engagement      — faculty flags / notes per student
    """
    conn = get_connection()
    cur  = conn.cursor()

    # ── Users table ────────────────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            username    TEXT    UNIQUE NOT NULL,
            password    TEXT    NOT NULL,           -- stored as SHA-256 hash
            role        TEXT    NOT NULL DEFAULT 'student',  -- 'student' | 'faculty'
            full_name   TEXT    NOT NULL,
            created_at  TEXT    DEFAULT (datetime('now'))
        )
    """)

    # ── Attendance table ────────────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id  INTEGER NOT NULL REFERENCES users(id),
            subject     TEXT    NOT NULL,
            date        TEXT    NOT NULL,           -- ISO-8601: YYYY-MM-DD
            status      TEXT    NOT NULL,           -- 'Present' | 'Absent'
            marked_by   INTEGER REFERENCES users(id),
            created_at  TEXT    DEFAULT (datetime('now'))
        )
    """)

    # ── Engagement table ────────────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS engagement (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id  INTEGER NOT NULL REFERENCES users(id),
            subject     TEXT    NOT NULL,
            date        TEXT    NOT NULL,
            flag        TEXT    NOT NULL,           -- e.g. 'Active Participation'
            notes       TEXT,
            faculty_id  INTEGER REFERENCES users(id),
            created_at  TEXT    DEFAULT (datetime('now'))
        )
    """)

    conn.commit()
    conn.close()


# ── User operations ─────────────────────────────────────────────────────────

def create_user(username: str, hashed_password: str, role: str, full_name: str) -> bool:
    """Insert a new user. Returns True on success, False if username is taken."""
    try:
        conn = get_connection()
        conn.execute(
            "INSERT INTO users (username, password, role, full_name) VALUES (?,?,?,?)",
            (username, hashed_password, role, full_name)
        )
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False


def get_user_by_username(username: str):
    """Return a user row dict or None."""
    conn = get_connection()
    row  = conn.execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_all_students():
    """Return a list of all users with role='student'."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, username, full_name FROM users WHERE role = 'student' ORDER BY full_name"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ── Attendance operations ────────────────────────────────────────────────────

def add_attendance(student_id: int, subject: str, date: str,
                   status: str, marked_by: int):
    """Insert one attendance record. Overwrites if same student/subject/date exists."""
    conn = get_connection()
    # Remove existing entry for same student+subject+date to avoid duplicates
    conn.execute(
        "DELETE FROM attendance WHERE student_id=? AND subject=? AND date=?",
        (student_id, subject, date)
    )
    conn.execute(
        "INSERT INTO attendance (student_id, subject, date, status, marked_by) VALUES (?,?,?,?,?)",
        (student_id, subject, date, status, marked_by)
    )
    conn.commit()
    conn.close()


def get_attendance_for_student(student_id: int):
    """Return all attendance rows for a student, joined with marker name."""
    conn = get_connection()
    rows = conn.execute("""
        SELECT a.id, a.subject, a.date, a.status,
               u.full_name AS marked_by_name, a.created_at
        FROM   attendance a
        LEFT   JOIN users u ON u.id = a.marked_by
        WHERE  a.student_id = ?
        ORDER  BY a.date DESC
    """, (student_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_attendance():
    """Return every attendance row (faculty view)."""
    conn = get_connection()
    rows = conn.execute("""
        SELECT a.id, s.full_name AS student_name, a.subject,
               a.date, a.status, u.full_name AS marked_by_name
        FROM   attendance a
        JOIN   users s ON s.id = a.student_id
        LEFT   JOIN users u ON u.id = a.marked_by
        ORDER  BY a.date DESC
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_attendance_summary(student_id: int):
    """
    Return per-subject summary: total classes, present count, percentage.
    """
    conn = get_connection()
    rows = conn.execute("""
        SELECT subject,
               COUNT(*)                                         AS total,
               SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END) AS present
        FROM   attendance
        WHERE  student_id = ?
        GROUP  BY subject
    """, (student_id,)).fetchall()
    conn.close()
    summary = []
    for r in rows:
        pct = round((r["present"] / r["total"]) * 100, 1) if r["total"] else 0
        summary.append({
            "subject":     r["subject"],
            "total":       r["total"],
            "present":     r["present"],
            "absent":      r["total"] - r["present"],
            "percentage":  pct
        })
    return summary


# ── Engagement operations ────────────────────────────────────────────────────

def add_engagement(student_id: int, subject: str, date: str,
                   flag: str, notes: str, faculty_id: int):
    """Insert one engagement / flag record."""
    conn = get_connection()
    conn.execute(
        "INSERT INTO engagement (student_id, subject, date, flag, notes, faculty_id) VALUES (?,?,?,?,?,?)",
        (student_id, subject, date, flag, notes, faculty_id)
    )
    conn.commit()
    conn.close()


def get_engagement_for_student(student_id: int):
    """Return all engagement records for a student."""
    conn = get_connection()
    rows = conn.execute("""
        SELECT e.id, e.subject, e.date, e.flag, e.notes,
               u.full_name AS faculty_name, e.created_at
        FROM   engagement e
        LEFT   JOIN users u ON u.id = e.faculty_id
        WHERE  e.student_id = ?
        ORDER  BY e.date DESC
    """, (student_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_engagement():
    """Return every engagement record (faculty view)."""
    conn = get_connection()
    rows = conn.execute("""
        SELECT e.id, s.full_name AS student_name, e.subject,
               e.date, e.flag, e.notes, u.full_name AS faculty_name
        FROM   engagement e
        JOIN   users s ON s.id = e.student_id
        LEFT   JOIN users u ON u.id = e.faculty_id
        ORDER  BY e.date DESC
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_engagement_trend(student_id: int):
    """Return engagement counts grouped by date for trend chart."""
    conn = get_connection()
    rows = conn.execute("""
        SELECT date, COUNT(*) AS count
        FROM   engagement
        WHERE  student_id = ?
        GROUP  BY date
        ORDER  BY date
    """, (student_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]
