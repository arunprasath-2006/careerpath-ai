import sqlite3, os

DB_PATH = os.path.join(os.path.dirname(__file__), "careerpath.db")

SCHEMA = """
DROP TABLE IF EXISTS user_skills;
DROP TABLE IF EXISTS career_skills;
DROP TABLE IF EXISTS careers;
DROP TABLE IF EXISTS skills;
DROP TABLE IF EXISTS fields;
DROP TABLE IF EXISTS users;

CREATE TABLE fields  (field_id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL);
CREATE TABLE careers (career_id INTEGER PRIMARY KEY, field_id INTEGER NOT NULL REFERENCES fields,
                      name TEXT NOT NULL, description TEXT);
CREATE TABLE skills  (skill_id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL);
CREATE TABLE career_skills (career_id INTEGER REFERENCES careers, skill_id INTEGER REFERENCES skills,
                      importance INTEGER NOT NULL CHECK (importance BETWEEN 1 AND 5),
                      PRIMARY KEY (career_id, skill_id));
CREATE TABLE users   (user_id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, password_hash TEXT);
CREATE TABLE user_skills (user_id INTEGER REFERENCES users, skill_id INTEGER REFERENCES skills,
                      level INTEGER NOT NULL CHECK (level BETWEEN 0 AND 3),
                      PRIMARY KEY (user_id, skill_id));
"""

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn
