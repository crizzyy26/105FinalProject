"""
QuickServe Medical Clinic - SQLite Database Layer
Handles all persistence: appointments, walk-in patients, served records.
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "quickserve.db")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row          # rows behave like dicts
    return conn


def init_db() -> None:
    """Create tables if they don't exist."""
    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS appointments (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_name    TEXT    NOT NULL,
                contact         TEXT,
                appointment_time TEXT   NOT NULL,   -- ISO format: YYYY-MM-DD HH:MM
                reason          TEXT,
                status          TEXT    DEFAULT 'Scheduled',  -- Scheduled | Served | Cancelled
                created_at      TEXT    DEFAULT (datetime('now','localtime'))
            );

            CREATE TABLE IF NOT EXISTS walkin_queue (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                queue_number    INTEGER NOT NULL,
                patient_name    TEXT    NOT NULL,
                contact         TEXT,
                urgency_level   INTEGER DEFAULT 1,  -- 1=Normal, 2=Moderate, 3=Urgent, 4=Critical
                urgency_label   TEXT    DEFAULT 'Normal',
                reason          TEXT,
                status          TEXT    DEFAULT 'Waiting',   -- Waiting | Serving | Served
                is_priority     INTEGER DEFAULT 0,           -- 0=FIFO, 1=Priority
                created_at      TEXT    DEFAULT (datetime('now','localtime'))
            );

            CREATE TABLE IF NOT EXISTS served_log (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_name    TEXT,
                patient_type    TEXT,   -- Appointment | Walk-in | Priority
                urgency_label   TEXT,
                served_at       TEXT    DEFAULT (datetime('now','localtime'))
            );
        """)


# ── Queue number generator ─────────────────────────────────────────────────────

def next_queue_number() -> int:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT MAX(queue_number) as mx FROM walkin_queue WHERE date(created_at) = date('now','localtime')"
        ).fetchone()
        return (row["mx"] or 0) + 1


# ── Appointment CRUD ───────────────────────────────────────────────────────────

def add_appointment(name: str, contact: str, appt_time: str, reason: str) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO appointments (patient_name, contact, appointment_time, reason) VALUES (?,?,?,?)",
            (name, contact, appt_time, reason)
        )
        return cur.lastrowid


def get_appointments(status_filter: str = None) -> list[dict]:
    with get_connection() as conn:
        if status_filter:
            rows = conn.execute(
                "SELECT * FROM appointments WHERE status=? ORDER BY appointment_time",
                (status_filter,)
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM appointments ORDER BY appointment_time"
            ).fetchall()
        return [dict(r) for r in rows]


def update_appointment_status(appt_id: int, status: str) -> None:
    with get_connection() as conn:
        conn.execute("UPDATE appointments SET status=? WHERE id=?", (status, appt_id))


def delete_appointment(appt_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM appointments WHERE id=?", (appt_id,))


# ── Walk-in Queue CRUD ─────────────────────────────────────────────────────────

def add_walkin(name: str, contact: str, urgency_level: int,
               urgency_label: str, reason: str, is_priority: bool) -> int:
    qnum = next_queue_number()
    with get_connection() as conn:
        cur = conn.execute(
            """INSERT INTO walkin_queue
               (queue_number, patient_name, contact, urgency_level, urgency_label, reason, is_priority)
               VALUES (?,?,?,?,?,?,?)""",
            (qnum, name, contact, urgency_level, urgency_label, reason, int(is_priority))
        )
        return qnum


def get_waiting_walkins() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM walkin_queue WHERE status='Waiting' ORDER BY is_priority DESC, urgency_level DESC, id ASC"
        ).fetchall()
        return [dict(r) for r in rows]


def get_all_walkins_today() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM walkin_queue WHERE date(created_at)=date('now','localtime') ORDER BY id"
        ).fetchall()
        return [dict(r) for r in rows]


def serve_next_walkin(is_priority_queue: bool) -> dict | None:
    with get_connection() as conn:
        if is_priority_queue:
            row = conn.execute(
                "SELECT * FROM walkin_queue WHERE status='Waiting' AND is_priority=1 ORDER BY urgency_level DESC, id ASC LIMIT 1"
            ).fetchone()
        else:
            row = conn.execute(
                "SELECT * FROM walkin_queue WHERE status='Waiting' AND is_priority=0 ORDER BY id ASC LIMIT 1"
            ).fetchone()

        if row:
            patient = dict(row)
            conn.execute("UPDATE walkin_queue SET status='Served' WHERE id=?", (patient["id"],))
            conn.execute(
                "INSERT INTO served_log (patient_name, patient_type, urgency_label) VALUES (?,?,?)",
                (patient["patient_name"],
                 "Priority" if is_priority_queue else "Walk-in",
                 patient["urgency_label"])
            )
            return patient
    return None


def get_served_log() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM served_log ORDER BY served_at DESC LIMIT 50"
        ).fetchall()
        return [dict(r) for r in rows]


def get_stats() -> dict:
    with get_connection() as conn:
        waiting   = conn.execute("SELECT COUNT(*) FROM walkin_queue WHERE status='Waiting'").fetchone()[0]
        served_td = conn.execute(
            "SELECT COUNT(*) FROM served_log WHERE date(served_at)=date('now','localtime')"
        ).fetchone()[0]
        appt_sched = conn.execute(
            "SELECT COUNT(*) FROM appointments WHERE status='Scheduled'"
        ).fetchone()[0]
        priority_w = conn.execute(
            "SELECT COUNT(*) FROM walkin_queue WHERE status='Waiting' AND is_priority=1"
        ).fetchone()[0]
    return {
        "waiting": waiting,
        "served_today": served_td,
        "appointments_scheduled": appt_sched,
        "priority_waiting": priority_w,
    }
