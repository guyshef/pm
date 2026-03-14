import os
import sqlite3
from typing import Optional

DB_PATH = os.getenv("DB_PATH", "pm.db")


def get_db_path() -> str:
    return os.getenv("DB_PATH", "pm.db")

SEED_COLUMNS = [
    ("col-backlog", "Backlog", 0),
    ("col-discovery", "Discovery", 1),
    ("col-progress", "In Progress", 2),
    ("col-review", "Review", 3),
    ("col-done", "Done", 4),
]

SEED_CARDS = [
    ("card-1", "col-backlog", "Align roadmap themes", "Draft quarterly themes with impact statements and metrics.", 0),
    ("card-2", "col-backlog", "Gather customer signals", "Review support tags, sales notes, and churn feedback.", 1),
    ("card-3", "col-discovery", "Prototype analytics view", "Sketch initial dashboard layout and key drill-downs.", 0),
    ("card-4", "col-progress", "Refine status language", "Standardize column labels and tone across the board.", 0),
    ("card-5", "col-progress", "Design card layout", "Add hierarchy and spacing for scanning dense lists.", 1),
    ("card-6", "col-review", "QA micro-interactions", "Verify hover, focus, and loading states.", 0),
    ("card-7", "col-done", "Ship marketing page", "Final copy approved and asset pack delivered.", 0),
    ("card-8", "col-done", "Close onboarding sprint", "Document release notes and share internally.", 1),
]


def get_conn(path: str = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(path: str = DB_PATH) -> None:
    with get_conn(path) as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id       INTEGER PRIMARY KEY,
                username TEXT UNIQUE NOT NULL
            );

            CREATE TABLE IF NOT EXISTS columns (
                id       TEXT PRIMARY KEY,
                user_id  INTEGER NOT NULL REFERENCES users(id),
                title    TEXT NOT NULL,
                position INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS cards (
                id        TEXT PRIMARY KEY,
                column_id TEXT NOT NULL REFERENCES columns(id),
                title     TEXT NOT NULL,
                details   TEXT NOT NULL DEFAULT '',
                position  INTEGER NOT NULL
            );
        """)

        # Seed default user if not present
        conn.execute(
            "INSERT OR IGNORE INTO users (id, username) VALUES (1, 'user')"
        )

        # Seed columns if board is empty
        if conn.execute("SELECT COUNT(*) FROM columns").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO columns (id, user_id, title, position) VALUES (?, 1, ?, ?)",
                SEED_COLUMNS,
            )
            conn.executemany(
                "INSERT INTO cards (id, column_id, title, details, position) VALUES (?, ?, ?, ?, ?)",
                SEED_CARDS,
            )


# --- Board ---

def get_board(user_id: int, path: str = DB_PATH) -> dict:
    with get_conn(path) as conn:
        cols = conn.execute(
            "SELECT id, title, position FROM columns WHERE user_id = ? ORDER BY position",
            (user_id,),
        ).fetchall()

        all_cards = conn.execute(
            """
            SELECT c.id, c.column_id, c.title, c.details, c.position
            FROM cards c
            JOIN columns col ON col.id = c.column_id
            WHERE col.user_id = ?
            ORDER BY c.position
            """,
            (user_id,),
        ).fetchall()

    cards_by_col: dict[str, list] = {col["id"]: [] for col in cols}
    cards_map: dict[str, dict] = {}
    for card in all_cards:
        d = dict(card)
        cards_map[d["id"]] = {"id": d["id"], "title": d["title"], "details": d["details"]}
        cards_by_col[d["column_id"]].append(d["id"])

    return {
        "columns": [
            {"id": col["id"], "title": col["title"], "cardIds": cards_by_col[col["id"]]}
            for col in cols
        ],
        "cards": cards_map,
    }


# --- Columns ---

def update_column_title(column_id: str, title: str, path: str = DB_PATH) -> Optional[dict]:
    with get_conn(path) as conn:
        conn.execute("UPDATE columns SET title = ? WHERE id = ?", (title, column_id))
        row = conn.execute("SELECT id, title, position FROM columns WHERE id = ?", (column_id,)).fetchone()
    return dict(row) if row else None


# --- Cards ---

def create_card(column_id: str, card_id: str, title: str, details: str, path: str = DB_PATH) -> dict:
    with get_conn(path) as conn:
        pos = conn.execute(
            "SELECT COALESCE(MAX(position) + 1, 0) FROM cards WHERE column_id = ?",
            (column_id,),
        ).fetchone()[0]
        conn.execute(
            "INSERT INTO cards (id, column_id, title, details, position) VALUES (?, ?, ?, ?, ?)",
            (card_id, column_id, title, details, pos),
        )
    return {"id": card_id, "title": title, "details": details}


def update_card(card_id: str, title: str, details: str, path: str = DB_PATH) -> Optional[dict]:
    with get_conn(path) as conn:
        conn.execute(
            "UPDATE cards SET title = ?, details = ? WHERE id = ?",
            (title, details, card_id),
        )
        row = conn.execute("SELECT id, title, details FROM cards WHERE id = ?", (card_id,)).fetchone()
    return dict(row) if row else None


def delete_card(card_id: str, path: str = DB_PATH) -> bool:
    with get_conn(path) as conn:
        cur = conn.execute("DELETE FROM cards WHERE id = ?", (card_id,))
    return cur.rowcount > 0


def move_card(card_id: str, to_column_id: str, position: int, path: str = DB_PATH) -> bool:
    with get_conn(path) as conn:
        # Shift other cards in target column to make room
        conn.execute(
            "UPDATE cards SET position = position + 1 WHERE column_id = ? AND position >= ?",
            (to_column_id, position),
        )
        cur = conn.execute(
            "UPDATE cards SET column_id = ?, position = ? WHERE id = ?",
            (to_column_id, position, card_id),
        )
        # Re-normalize positions in affected columns
        for (col_id,) in conn.execute(
            "SELECT DISTINCT column_id FROM cards WHERE id = ? OR column_id = ?",
            (card_id, to_column_id),
        ).fetchall():
            _normalize_positions(conn, col_id)
    return cur.rowcount > 0


def _normalize_positions(conn: sqlite3.Connection, column_id: str) -> None:
    rows = conn.execute(
        "SELECT id FROM cards WHERE column_id = ? ORDER BY position", (column_id,)
    ).fetchall()
    for i, row in enumerate(rows):
        conn.execute("UPDATE cards SET position = ? WHERE id = ?", (i, row["id"]))
