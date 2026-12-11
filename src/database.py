import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "onboarding.db"
TASKS = {
    "Software Engineer": ["Submit identity documents", "Complete HR orientation", "Configure laptop", "Complete security training", "Set up development environment"],
    "Data Analyst": ["Submit identity documents", "Complete HR orientation", "Configure laptop", "Complete security training", "Request analytics access"],
    "HR Specialist": ["Submit identity documents", "Complete HR orientation", "Configure laptop", "Complete security training", "Review HR policies"],
}

def connect(path=DB_PATH):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def initialize(path=DB_PATH):
    with connect(path) as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS employees (employee_id TEXT PRIMARY KEY, name TEXT NOT NULL, role TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS tasks (employee_id TEXT NOT NULL, task TEXT NOT NULL, completed INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY(employee_id,task), FOREIGN KEY(employee_id) REFERENCES employees(employee_id));
        """)
        for emp_id,name,role in [("EMP101","Alex","Software Engineer"),("EMP102","Sam","Data Analyst"),("EMP103","Taylor","HR Specialist")]:
            conn.execute("INSERT OR IGNORE INTO employees VALUES (?,?,?)", (emp_id,name,role))
            for task in TASKS[role]:
                conn.execute("INSERT OR IGNORE INTO tasks VALUES (?,?,0)",(emp_id,task))
