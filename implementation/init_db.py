import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "lab.db")

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    cohort TEXT NOT NULL,
    score INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS courses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    credits INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS enrollments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    course_id INTEGER NOT NULL,
    status TEXT NOT NULL,
    FOREIGN KEY(student_id) REFERENCES students(id),
    FOREIGN KEY(course_id) REFERENCES courses(id)
);
"""

SEED_SQL = """
INSERT INTO students (name, cohort, score) VALUES
    ('Alice Smith', 'A1', 85),
    ('Bob Johnson', 'A1', 92),
    ('Charlie Brown', 'B2', 78),
    ('Diana Prince', 'A1', 95),
    ('Evan Wright', 'B2', 88);

INSERT INTO courses (title, credits) VALUES
    ('Introduction to Programming', 3),
    ('Database Systems', 4),
    ('Web Development', 3);

INSERT INTO enrollments (student_id, course_id, status) VALUES
    (1, 1, 'enrolled'),
    (1, 2, 'completed'),
    (2, 1, 'enrolled'),
    (3, 3, 'enrolled'),
    (4, 2, 'enrolled'),
    (5, 1, 'dropped');
"""

def create_database():
    """
    1. Open SQLite database file.
    2. Execute schema SQL.
    3. Execute seed SQL.
    4. Commit.
    5. Return database path.
    """
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH) # Start fresh

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create tables
    cursor.executescript(SCHEMA_SQL)
    
    # Insert seed data
    cursor.executescript(SEED_SQL)
    
    conn.commit()
    conn.close()
    
    print(f"Database initialized at {DB_PATH}")
    return DB_PATH

if __name__ == "__main__":
    create_database()
