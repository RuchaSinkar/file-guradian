
import sys
import sqlite3
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import backup_integrity


def setup_test_database(tmp_path, monkeypatch, backup, original_hash):
    test_db = tmp_path / "test.db"

    monkeypatch.setattr(backup_integrity, "DB_PATH", test_db)

    with sqlite3.connect(test_db) as connection:
        connection.execute("""
            CREATE TABLE file_operations (
                id INTEGER PRIMARY KEY,
                filename TEXT,
                backup_path TEXT,
                file_hash TEXT
            )
        """)

        connection.execute("""
            INSERT INTO file_operations
            (id, filename, backup_path, file_hash)
            VALUES (1, 'report.txt', ?, ?)
        """, (str(backup), original_hash))

    return test_db


def test_intact_backup(tmp_path, monkeypatch, capsys):
    backup = tmp_path / "report.txt"
    backup.write_text("Original content")

    original_hash = backup_integrity.calculate_hash(backup)

    setup_test_database(
        tmp_path, monkeypatch, backup, original_hash
    )

    backup_integrity.check_backup_integrity()

    output = capsys.readouterr().out

    assert "[BACKUP INTACT]" in output
    assert "Intact: 1" in output


def test_corrupted_backup(tmp_path, monkeypatch, capsys):
    backup = tmp_path / "report.txt"
    backup.write_text("Modified content")

    original_hash = backup_integrity.calculate_hash(backup)
    original_hash = "incorrect_hash"

    setup_test_database(
        tmp_path, monkeypatch, backup, original_hash
    )

    backup_integrity.check_backup_integrity()

    output = capsys.readouterr().out

    assert "[BACKUP CORRUPTED]" in output
    assert "Corrupted: 1" in output


def test_missing_backup(tmp_path, monkeypatch, capsys):
    backup = tmp_path / "missing.txt"

    setup_test_database(
        tmp_path, monkeypatch, backup, "some_hash"
    )

    backup_integrity.check_backup_integrity()

    output = capsys.readouterr().out

    assert "[MISSING BACKUP]" in output
    assert "Missing: 1" in output
