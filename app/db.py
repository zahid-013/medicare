import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 name TEXT NOT NULL,
 email TEXT NOT NULL UNIQUE,
 password TEXT NOT NULL,
 role TEXT NOT NULL CHECK(role IN ('patient','doctor','admin')),
 specialization TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS appointments (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 patient_id INTEGER NOT NULL REFERENCES users(id),
 doctor_id INTEGER NOT NULL REFERENCES users(id),
 date TEXT NOT NULL,
 time TEXT NOT NULL,
 status TEXT NOT NULL DEFAULT 'Booked'
);
CREATE TABLE IF NOT EXISTS prescriptions (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 appointment_id INTEGER NOT NULL REFERENCES appointments(id),
 notes TEXT NOT NULL,
 created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""

def connect(path="medicare.db"):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def initialize(path="medicare.db"):
    Path(path).parent.mkdir(parents=True, exist_ok=True) if str(path) != ":memory:" else None
    conn = connect(path)
    conn.executescript(SCHEMA)
    conn.commit()
    return conn
