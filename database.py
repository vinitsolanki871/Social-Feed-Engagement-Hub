import sqlite3
import os
from data_generator import generate_all

DB_PATH = "socialverse.db"

CREATE_TABLES = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL,
    bio TEXT,
    followers INTEGER DEFAULT 0,
    following INTEGER DEFAULT 0,
    joined_at TEXT
);

CREATE TABLE IF NOT EXISTS posts (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    content TEXT NOT NULL,
    category TEXT,
    hashtags TEXT,
    image_url TEXT,
    created_at TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS likes (
    id INTEGER PRIMARY KEY,
    post_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    created_at TEXT,
    FOREIGN KEY (post_id) REFERENCES posts(id),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS comments (
    id INTEGER PRIMARY KEY,
    post_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    content TEXT NOT NULL,
    created_at TEXT,
    FOREIGN KEY (post_id) REFERENCES posts(id),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS shares (
    id INTEGER PRIMARY KEY,
    post_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    created_at TEXT,
    FOREIGN KEY (post_id) REFERENCES posts(id),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS hashtags (
    id INTEGER PRIMARY KEY,
    post_id INTEGER NOT NULL,
    tag TEXT NOT NULL,
    FOREIGN KEY (post_id) REFERENCES posts(id)
);
"""

def get_connection():
    return sqlite3.connect(DB_PATH)

def init_db():
    if os.path.exists(DB_PATH):
        return  # already initialized

    conn = get_connection()
    cur = conn.cursor()

    for stmt in CREATE_TABLES.strip().split(";"):
        stmt = stmt.strip()
        if stmt:
            cur.execute(stmt)

    users, posts, likes, comments, shares, hashtags = generate_all()

    cur.executemany(
        "INSERT OR IGNORE INTO users VALUES (:id,:username,:email,:bio,:followers,:following,:joined_at)", users)
    cur.executemany(
        "INSERT OR IGNORE INTO posts VALUES (:id,:user_id,:content,:category,:hashtags,:image_url,:created_at)", posts)
    cur.executemany(
        "INSERT OR IGNORE INTO likes VALUES (:id,:post_id,:user_id,:created_at)", likes)
    cur.executemany(
        "INSERT OR IGNORE INTO comments VALUES (:id,:post_id,:user_id,:content,:created_at)", comments)
    cur.executemany(
        "INSERT OR IGNORE INTO shares VALUES (:id,:post_id,:user_id,:created_at)", shares)
    cur.executemany(
        "INSERT OR IGNORE INTO hashtags VALUES (:id,:post_id,:tag)", hashtags)

    conn.commit()
    conn.close()
