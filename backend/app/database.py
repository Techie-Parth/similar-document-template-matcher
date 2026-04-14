import sqlite3
from pathlib import Path
from typing import Iterator

from app.models import Template


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
DATABASE_PATH = DATA_DIR / "templates.db"


def init_storage() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    UPLOAD_DIR.mkdir(exist_ok=True)
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS templates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                file_name TEXT NOT NULL,
                file_path TEXT NOT NULL,
                extracted_text TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        connection.commit()


def get_connection() -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
    finally:
        connection.close()


def insert_template(connection: sqlite3.Connection, template: Template) -> Template:
    cursor = connection.execute(
        """
        INSERT INTO templates (name, category, file_name, file_path, extracted_text, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            template.name,
            template.category,
            template.file_name,
            template.file_path,
            template.extracted_text,
            template.created_at.isoformat(),
        ),
    )
    connection.commit()
    template.id = int(cursor.lastrowid)
    return template


def list_templates(connection: sqlite3.Connection) -> list[Template]:
    rows = connection.execute("SELECT * FROM templates ORDER BY created_at DESC").fetchall()
    return [_row_to_template(row) for row in rows]


def get_template(connection: sqlite3.Connection, template_id: int) -> Template | None:
    row = connection.execute("SELECT * FROM templates WHERE id = ?", (template_id,)).fetchone()
    return _row_to_template(row) if row else None


def delete_template_record(connection: sqlite3.Connection, template_id: int) -> None:
    connection.execute("DELETE FROM templates WHERE id = ?", (template_id,))
    connection.commit()


def _row_to_template(row: sqlite3.Row) -> Template:
    return Template(
        id=row["id"],
        name=row["name"],
        category=row["category"],
        file_name=row["file_name"],
        file_path=row["file_path"],
        extracted_text=row["extracted_text"],
        created_at=row["created_at"],
    )
