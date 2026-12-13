
import sys
import sqlite3
from pathlib import Path
from datetime import datetime, timedelta

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import backup_cleanup
import database


def setup_test_db(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    backup_root = tmp_path / "backups"
    backup_root.mkdir()

    monkeypatch.setattr(database, "DB_PATH", db_path)
    monkeypatch.setattr(backup_cleanup, "DB_PATH", db_path)
    monkeypatch.setattr(backup_cleanup, "BACKUP_ROOT", backup_root.resolve())

    database.initialize_database()
    database.add_backup_path_column()

    return db_path, backup_root


def add_backup(db_path, filename, backup_path, created_at, operation_id=None):
    with sqlite3.connect(db_path) as connection:
        connection.execute("""
            INSERT INTO file_operations
            (filename, original_path, destination_path,
             category, file_hash, action, backup_path, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            filename, "original", "destination",
            "Documents", "abc123", "ORGANIZE",
            str(backup_path), created_at
        ))


def test_expired_backup_is_deleted(tmp_path, monkeypatch):
    db_path, backup_root = setup_test_db(tmp_path, monkeypatch)

    backup = backup_root / "old.txt"
    backup.write_text("Old backup")

    old_date = (datetime.now() - timedelta(days=40)).strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    add_backup(db_path, "old.txt", backup, old_date)

    backup_cleanup.delete_expired_backups()

    assert not backup.exists()

    with sqlite3.connect(db_path) as connection:
        result = connection.execute(
            "SELECT backup_path FROM file_operations"
        ).fetchone()[0]

    assert result is None


def test_shared_backup_is_not_deleted(tmp_path, monkeypatch):
    db_path, backup_root = setup_test_db(tmp_path, monkeypatch)

    backup = backup_root / "shared.txt"
    backup.write_text("Shared backup")

    old_date = (datetime.now() - timedelta(days=40)).strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    add_backup(db_path, "shared.txt", backup, old_date)
    add_backup(db_path, "shared.txt", backup, old_date)

    backup_cleanup.delete_expired_backups()

    assert backup.exists()


def test_backup_outside_backup_folder_is_not_deleted(tmp_path, monkeypatch):
    db_path, backup_root = setup_test_db(tmp_path, monkeypatch)

    outside_file = tmp_path / "important.txt"
    outside_file.write_text("Important data")

    old_date = (datetime.now() - timedelta(days=40)).strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    add_backup(db_path, "important.txt", outside_file, old_date)

    backup_cleanup.delete_expired_backups()

    assert outside_file.exists()
