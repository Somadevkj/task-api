import os

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row

load_dotenv()  # reads .env
DATABASE_URL = os.environ["DATABASE_URL"]


def connect():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def init_db():
    with connect() as conn:  # commits and closes automatically
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id SERIAL PRIMARY KEY,
                title TEXT NOT NULL,
                done BOOLEAN NOT NULL DEFAULT FALSE
            )
        """)
        total = conn.execute("SELECT COUNT(*) AS total FROM tasks").fetchone()["total"]
        if total == 0:
            with conn.cursor() as cur:
                cur.executemany(
                    "INSERT INTO tasks (title, done) VALUES (%s, %s)",
                    [
                        ("Read the assignment", True),
                        ("Build the API", False),
                        ("Publish to GitHub", False),
                    ],
                )


def list_tasks():
    with connect() as conn:
        return conn.execute("SELECT id, title, done FROM tasks ORDER BY id").fetchall()


def get_task(task_id):
    with connect() as conn:
        return conn.execute(
            "SELECT id, title, done FROM tasks WHERE id = %s", (task_id,)
        ).fetchone()