import os
import sqlite3

DATABASE_URL = os.getenv("DATABASE_URL", "todo.db")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DATABASE_URL, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def create_table() -> None:
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS todos (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                title       TEXT    NOT NULL,
                description TEXT,
                status      TEXT    NOT NULL DEFAULT 'pending',
                created_at  TEXT    NOT NULL DEFAULT (datetime('now'))
            )
        """)


def get_all_todos(status: str | None) -> list[dict]:
    with get_connection() as conn:
        if status is not None:
            cursor = conn.execute(
                "SELECT * FROM todos WHERE status = ? ORDER BY created_at DESC",
                (status,),
            )
        else:
            cursor = conn.execute("SELECT * FROM todos ORDER BY created_at DESC")
        return [dict(row) for row in cursor.fetchall()]


def get_todo_by_id(todo_id: int) -> dict | None:
    with get_connection() as conn:
        cursor = conn.execute("SELECT * FROM todos WHERE id = ?", (todo_id,))
        row = cursor.fetchone()
        return dict(row) if row else None


def create_todo(title: str, description: str | None) -> dict:
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO todos (title, description) VALUES (?, ?)",
            (title, description),
        )
        last_id = cursor.lastrowid
    return get_todo_by_id(last_id)


def update_todo(todo_id: int, fields: dict) -> dict | None:
    set_clauses = ", ".join(f"{k} = ?" for k in fields)
    values = list(fields.values()) + [todo_id]
    with get_connection() as conn:
        cursor = conn.execute(
            f"UPDATE todos SET {set_clauses} WHERE id = ?", values
        )
        if cursor.rowcount == 0:
            return None
    return get_todo_by_id(todo_id)


def delete_todo(todo_id: int) -> bool:
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
        return cursor.rowcount > 0
