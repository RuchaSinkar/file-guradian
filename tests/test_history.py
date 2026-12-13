
import sys
import sqlite3
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import history
import database


def test_missing_organized_file_becomes_deleted(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    monkeypatch.setattr(database, "DB_PATH", db_path)
    monkeypatch.setattr(history, "DB_PATH", db_path)

    database.initialize_database()
    database.add_backup_path_column()

    original = tmp_path / "original.txt"
    organized = tmp_path / "organized.txt"
    original.write_text("Test")

    database.log_file_operation(
        "original.txt", original, organized,
        "Documents", "abc123", "ORGANIZE"
    )

    history.show_history()

    with sqlite3.connect(db_path) as connection:
        status = connection.execute(
            "SELECT status FROM file_operations"
        ).fetchone()[0]

    assert status == "DELETED"


def test_missing_restored_file_becomes_deleted(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    monkeypatch.setattr(database, "DB_PATH", db_path)
    monkeypatch.setattr(history, "DB_PATH", db_path)

    database.initialize_database()
    database.add_backup_path_column()

    original = tmp_path / "original.txt"
    organized = tmp_path / "organized.txt"

    database.log_file_operation(
        "original.txt", original, organized,
        "Documents", "abc123", "ORGANIZE",
        status="RESTORED"
    )

    history.show_history()

    with sqlite3.connect(db_path) as connection:
        status = connection.execute(
            "SELECT status FROM file_operations"
        ).fetchone()[0]

    assert status == "DELETED"
