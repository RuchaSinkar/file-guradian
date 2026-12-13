
import sys
import sqlite3
import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import database


def test_connection_closes_after_success(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    monkeypatch.setattr(database, "DB_PATH", db_path)

    original_connect = sqlite3.connect
    connections = []

    def tracked_connect(path):
        connection = original_connect(path)
        connections.append(connection)
        return connection

    monkeypatch.setattr(database.sqlite3, "connect", tracked_connect)

    with database.get_db_connection():
        pass

    with pytest.raises(sqlite3.ProgrammingError):
        connections[0].execute("SELECT 1")


def test_successful_transaction_is_committed(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    monkeypatch.setattr(database, "DB_PATH", db_path)

    with database.get_db_connection() as connection:
        connection.execute("CREATE TABLE test (value TEXT)")
        connection.execute("INSERT INTO test VALUES ('saved')")

    with sqlite3.connect(db_path) as connection:
        result = connection.execute(
            "SELECT value FROM test"
        ).fetchone()

    assert result[0] == "saved"


def test_failed_transaction_is_rolled_back(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    monkeypatch.setattr(database, "DB_PATH", db_path)

    with sqlite3.connect(db_path) as connection:
        connection.execute("CREATE TABLE test (value TEXT)")

    with pytest.raises(RuntimeError):
        with database.get_db_connection() as connection:
            connection.execute("INSERT INTO test VALUES ('failed')")
            raise RuntimeError("Simulated database failure")

    with sqlite3.connect(db_path) as connection:
        result = connection.execute(
            "SELECT COUNT(*) FROM test"
        ).fetchone()

    assert result[0] == 0
