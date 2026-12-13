
import sys
import sqlite3
import shutil
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import backup_restore


def setup_test_database(tmp_path, monkeypatch, destination, backup):
    test_db = tmp_path / "test.db"

    monkeypatch.setattr(backup_restore, "DB_PATH", test_db)

    with sqlite3.connect(test_db) as connection:
        connection.execute("""
            CREATE TABLE file_operations (
                id INTEGER PRIMARY KEY,
                filename TEXT,
                destination_path TEXT,
                backup_path TEXT,
                status TEXT
            )
        """)

        connection.execute("""
            INSERT INTO file_operations
            (id, filename, destination_path, backup_path, status)
            VALUES (1, 'report.txt', ?, ?, 'MODIFIED')
        """, (str(destination), str(backup)))

    return test_db


def test_recovers_modified_file(tmp_path, monkeypatch):
    destination = tmp_path / "organized" / "report.txt"
    backup = tmp_path / "backups" / "report.txt"

    destination.parent.mkdir()
    backup.parent.mkdir()

    destination.write_text("Modified content")
    backup.write_text("Original content")

    test_db = setup_test_database(
        tmp_path, monkeypatch, destination, backup
    )

    backup_restore.restore_from_backup(1)

    assert destination.read_text() == "Original content"

    with sqlite3.connect(test_db) as connection:
        status = connection.execute(
            "SELECT status FROM file_operations WHERE id = 1"
        ).fetchone()[0]

    assert status == "SUCCESS"


def test_recovers_deleted_file(tmp_path, monkeypatch):
    destination = tmp_path / "organized" / "report.txt"
    backup = tmp_path / "backups" / "report.txt"

    backup.parent.mkdir()
    backup.write_text("Original content")

    test_db = setup_test_database(
        tmp_path, monkeypatch, destination, backup
    )

    backup_restore.restore_from_backup(1)

    assert destination.exists()
    assert destination.read_text() == "Original content"


def test_handles_missing_backup(tmp_path, monkeypatch):
    destination = tmp_path / "organized" / "report.txt"
    backup = tmp_path / "missing_backup.txt"

    test_db = setup_test_database(
        tmp_path, monkeypatch, destination, backup
    )

    backup_restore.restore_from_backup(1)

    assert not destination.exists()

    with sqlite3.connect(test_db) as connection:
        status = connection.execute(
            "SELECT status FROM file_operations WHERE id = 1"
        ).fetchone()[0]

    assert status == "MODIFIED"
