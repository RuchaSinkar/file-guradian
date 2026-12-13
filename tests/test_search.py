
import sys
import sqlite3
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import search


def setup_test_database(tmp_path, monkeypatch):
    test_db = tmp_path / "test.db"

    monkeypatch.setattr(search, "DB_PATH", test_db)

    with sqlite3.connect(test_db) as connection:
        connection.execute("""
            CREATE TABLE file_operations (
                id INTEGER PRIMARY KEY,
                filename TEXT,
                category TEXT,
                action TEXT,
                status TEXT,
                destination_path TEXT
            )
        """)

        connection.executemany("""
            INSERT INTO file_operations
            (filename, category, action, status, destination_path)
            VALUES (?, ?, ?, ?, ?)
        """, [
            ("report.pdf", "Documents", "ORGANIZE", "SUCCESS", "organized/report.pdf"),
            ("photo.jpg", "Images", "ORGANIZE", "SUCCESS", "organized/photo.jpg"),
            ("broken.txt", "Documents", "ORGANIZE", "FAILED", "organized/broken.txt")
        ])

    return test_db


def test_search_by_filename(tmp_path, monkeypatch, capsys):
    setup_test_database(tmp_path, monkeypatch)

    inputs = iter(["report", "", ""])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    search.search_files()

    output = capsys.readouterr().out

    assert "report.pdf" in output
    assert "photo.jpg" not in output


def test_search_by_category(tmp_path, monkeypatch, capsys):
    setup_test_database(tmp_path, monkeypatch)

    inputs = iter(["", "Images", ""])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    search.search_files()

    output = capsys.readouterr().out

    assert "photo.jpg" in output
    assert "report.pdf" not in output


def test_search_by_status(tmp_path, monkeypatch, capsys):
    setup_test_database(tmp_path, monkeypatch)

    inputs = iter(["", "", "FAILED"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    search.search_files()

    output = capsys.readouterr().out

    assert "broken.txt" in output
    assert "report.pdf" not in output


def test_search_with_no_results(tmp_path, monkeypatch, capsys):
    setup_test_database(tmp_path, monkeypatch)

    inputs = iter(["unknown", "", ""])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    search.search_files()

    output = capsys.readouterr().out

    assert "No matching files found." in output


def test_search_with_multiple_filters(tmp_path, monkeypatch, capsys):
    setup_test_database(tmp_path, monkeypatch)

    inputs = iter(["report", "Documents", "SUCCESS"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    search.search_files()

    output = capsys.readouterr().out

    assert "report.pdf" in output
    assert "broken.txt" not in output
    assert "photo.jpg" not in output
