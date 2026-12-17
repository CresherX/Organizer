import sqlite3

DB_FILE = "note.db"


def _connect():
    return sqlite3.connect(DB_FILE)


def init_db():
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS note (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            desc TEXT,
            created_at TEXT,
            redacted_at TEXT,
            in_trashcan INTEGER
        )
    """)
    conn.commit()
    conn.close()


def get_notes(in_trashcan, query=""):
    conn = _connect()
    cursor = conn.cursor()
    if query:
        like = "%" + query + "%"
        cursor.execute(
            "SELECT id, title, desc, created_at, redacted_at, in_trashcan "
            "FROM note "
            "WHERE in_trashcan = ? AND (title LIKE ? OR desc LIKE ?) "
            "ORDER BY id DESC",
            (in_trashcan, like, like),
        )
    else:
        cursor.execute(
            "SELECT id, title, desc, created_at, redacted_at, in_trashcan "
            "FROM note WHERE in_trashcan = ? ORDER BY id DESC",
            (in_trashcan,),
        )
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_note(note_id):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, title, desc, created_at, redacted_at, in_trashcan "
        "FROM note WHERE id = ?",
        (note_id,),
    )
    row = cursor.fetchone()
    conn.close()
    return row


def add_note(title, desc, created_at, redacted_at, in_trashcan=0):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO note (title, desc, created_at, redacted_at, in_trashcan) "
        "VALUES (?, ?, ?, ?, ?)",
        (title, desc, created_at, redacted_at, in_trashcan),
    )
    conn.commit()
    note_id = cursor.lastrowid
    conn.close()
    return note_id


def update_note(note_id, title, desc, redacted_at):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE note SET title = ?, desc = ?, redacted_at = ? WHERE id = ?",
        (title, desc, redacted_at, note_id),
    )
    conn.commit()
    conn.close()


def set_trashcan(note_id, value):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute("UPDATE note SET in_trashcan = ? WHERE id = ?", (value, note_id))
    conn.commit()
    conn.close()


def count_notes(in_trashcan):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM note WHERE in_trashcan = ?", (in_trashcan,))
    n = cursor.fetchone()[0]
    conn.close()
    return n
