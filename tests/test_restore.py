
import sys
import sqlite3
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import restore


def setup_test_database(tmp_path, monkeypatch, original, destination, status="SUCCESS"):
    test_db = tmp_path / "test.db"

    monkeypatch.setattr(restore, "DB_PATH", test_db)

    with sqlite3.connect(test_db) as connection:
        connection.execute("""
            CREATE TABLE file_operations (
                id INTEGER PRIMARY KEY,
                original_path TEXT,
                destination_path TEXT,
                status TEXT
            )
        """)

        connection.execute("""
            INSERT INTO file_operations
            (id, original_path, destination_path, status)
            VALUES (1, ?, ?, ?)
        """, (str(original), str(destination), status))

    return test_db


def test_successful_restoration(tmp_path, monkeypatch):
    original = tmp_path / "source" / "report.txt"
    destination = tmp_path / "organized" / "report.txt"

    destination.parent.mkdir()
    destination.write_text("Original content")

    test_db = setup_test_database(
        tmp_path, monkeypatch, original, destination
    )

    restore.restore_file(1)

    assert original.exists()
    assert original.read_text() == "Original content"
    assert not destination.exists()

    with sqlite3.connect(test_db) as connection:
        status = connection.execute(
            "SELECT status FROM file_operations WHERE id = 1"
        ).fetchone()[0]

    assert status == "RESTORED"


def test_invalid_operation_id(tmp_path, monkeypatch, capsys):
    original = tmp_path / "source.txt"
    destination = tmp_path / "organized.txt"

    setup_test_database(
        tmp_path, monkeypatch, original, destination
    )

    restore.restore_file(99)

    output = capsys.readouterr().out
    assert "Operation not found!" in output


def test_missing_organized_file(tmp_path, monkeypatch, capsys):
    original = tmp_path / "source.txt"
    destination = tmp_path / "missing.txt"

    setup_test_database(
        tmp_path, monkeypatch, original, destination
    )

    restore.restore_file(1)

    output = capsys.readouterr().out
    assert "Organized file does not exist!" in output
    assert not original.exists()


def test_prevents_restoring_unsuccessful_operation(
    tmp_path, monkeypatch, capsys
):
    original = tmp_path / "source.txt"
    destination = tmp_path / "organized.txt"

    setup_test_database(
        tmp_path, monkeypatch, original, destination,
        status="RESTORED"
    )

    restore.restore_file(1)

    output = capsys.readouterr().out
    assert "Cannot restore an unsuccessful operation." in output


def test_restoration_handles_filename_conflict(tmp_path, monkeypatch):
    original = tmp_path / "source" / "report.txt"
    destination = tmp_path / "organized" / "report.txt"

    original.parent.mkdir()
    destination.parent.mkdir()

    original.write_text("Existing file")
    destination.write_text("File to restore")

    setup_test_database(
        tmp_path, monkeypatch, original, destination
    )

    restore.restore_file(1)

    restored_copy = original.parent / "report_1.txt"

    assert original.read_text() == "Existing file"
    assert restored_copy.read_text() == "File to restore"
    assert not destination.exists()
