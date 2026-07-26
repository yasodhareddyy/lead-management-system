import os
import sqlite3
from datetime import datetime
from flask import current_app, g
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("DATABASE", os.path.join(BASE_DIR, "lead_management.db"))


def get_db():
    if "db" not in g:
        db_path = current_app.config.get("DATABASE", DB_PATH) if current_app else DB_PATH
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        g.db = conn
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            company TEXT NOT NULL,
            source TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'New',
            assigned_to INTEGER DEFAULT NULL,
            notes TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'member',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lead_id INTEGER NOT NULL,
            action TEXT NOT NULL,
            details TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    db.commit()

    admin_password = os.environ.get("ADMIN_PASSWORD", "admin")
    member_password = os.environ.get("MEMBER_PASSWORD", "member")
    db.execute(
        "INSERT OR IGNORE INTO users (id, username, password, role) VALUES (?, ?, ?, ?)",
        (1, "admin", generate_password_hash(admin_password), "admin"),
    )
    db.execute(
        "INSERT OR IGNORE INTO users (id, username, password, role) VALUES (?, ?, ?, ?)",
        (2, "member", generate_password_hash(member_password), "member"),
    )
    db.commit()


def authenticate_user(username, password):
    username = username.strip()
    user = get_db().execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    if not user:
        return None
    if check_password_hash(user["password"], password):
        return user
    return None


def record_activity(lead_id, action, details, db=None):
    if db is None:
        db = get_db()
    db.execute(
        "INSERT INTO activities (lead_id, action, details) VALUES (?, ?, ?)",
        (lead_id, action, details),
    )
    db.commit()


def create_lead(payload, db=None):
    if db is None:
        db = get_db()

    name = payload.get("name", "").strip()
    email = payload.get("email", "").strip()
    company = payload.get("company", "").strip()
    source = payload.get("source", "").strip()
    if not all([name, email, company, source]):
        raise ValueError("All fields are required")

    cursor = db.execute(
        """
        INSERT INTO leads (name, email, company, source, status, created_at, updated_at)
        VALUES (?, ?, ?, ?, 'New', ?, ?)
        """,
        (name, email, company, source, datetime.utcnow().isoformat(), datetime.utcnow().isoformat()),
    )
    db.commit()
    lead_id = cursor.lastrowid
    record_activity(lead_id, "Lead captured", f"{name} submitted a lead for {company} through {source}", db=db)
    return lead_id


def update_lead_status(lead_id, status, db=None):
    if db is None:
        db = get_db()
    db.execute("UPDATE leads SET status = ?, updated_at = ? WHERE id = ?", (status, datetime.utcnow().isoformat(), lead_id))
    db.commit()
    record_activity(lead_id, "Status updated", f"Status changed to {status}", db=db)


def assign_lead(lead_id, assigned_to, db=None):
    if db is None:
        db = get_db()
    db.execute("UPDATE leads SET assigned_to = ?, updated_at = ? WHERE id = ?", (assigned_to, datetime.utcnow().isoformat(), lead_id))
    db.commit()
    record_activity(lead_id, "Assigned", f"Lead assigned to user {assigned_to}", db=db)


def append_note(lead_id, note, db=None):
    if db is None:
        db = get_db()
    lead = db.execute("SELECT notes FROM leads WHERE id = ?", (lead_id,)).fetchone()
    if not lead:
        raise ValueError("Lead not found")
    existing_notes = lead["notes"] or ""
    timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M")
    new_notes = f"{existing_notes}\n[{timestamp}] {note}".strip()
    db.execute("UPDATE leads SET notes = ?, updated_at = ? WHERE id = ?", (new_notes, datetime.utcnow().isoformat(), lead_id))
    db.commit()
    record_activity(lead_id, "Note added", note, db=db)
