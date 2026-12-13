import sys
import sqlite3
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import database


def test_file_operation_is_logged(tmp_path, monkeypatch):
    test_db = tmp_path / "test.db"

    monkeypatch.setattr(database, "DB_PATH", test_db)

    database.initialize_database()
    database.add_status_column()
    database.add_backup_path_column()

    database.log_file_operation(
        filename="report.txt",
        original_path="test_folder/report.txt",
        destination_path="organized/Documents/report.txt",
        category="Documents",
        file_hash="abc123",
        action="ORGANIZE"
    )

    connection = sqlite3.connect(test_db)
    cursor = connection.cursor()

    cursor.execute("SELECT filename, status FROM file_operations")
    record = cursor.fetchone()

    connection.close()

    assert record == ("report.txt", "SUCCESS")


def test_failed_operation_is_logged(tmp_path, monkeypatch):
    test_db = tmp_path / "test.db"

    monkeypatch.setattr(database, "DB_PATH", test_db)

    database.initialize_database()
    database.add_status_column()
    database.add_backup_path_column()

    database.log_file_operation(
        filename="broken.txt",
        original_path="test_folder/broken.txt",
        destination_path="organized/Others/broken.txt",
        category="Others",
        file_hash="xyz123",
        action="ORGANIZE",
        status="FAILED"
    )

    connection = sqlite3.connect(test_db)
    cursor = connection.cursor()

    cursor.execute("SELECT status FROM file_operations")
    record = cursor.fetchone()

    connection.close()

    assert record[0] == "FAILED"


def test_records_are_isolated_between_databases(tmp_path, monkeypatch):
    db1 = tmp_path / "first.db"
    db2 = tmp_path / "second.db"

    monkeypatch.setattr(database, "DB_PATH", db1)
    database.initialize_database()
    database.add_status_column()
    database.add_backup_path_column()

    database.log_file_operation(
        "first.txt", "original/first.txt",
        "organized/first.txt", "Documents",
        "hash1", "ORGANIZE"
    )

    monkeypatch.setattr(database, "DB_PATH", db2)
    database.initialize_database()
    database.add_status_column()
    database.add_backup_path_column()

    with sqlite3.connect(db2) as connection:
        count = connection.execute(
            "SELECT COUNT(*) FROM file_operations"
        ).fetchone()[0]

    assert count == 0