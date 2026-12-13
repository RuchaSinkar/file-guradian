
import sys
from pathlib import Path
import sqlite3
import json

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import database
import storage_history


def test_record_storage_snapshot(tmp_path, monkeypatch):

    test_db = tmp_path / "test.db"
    monkeypatch.setattr(database, "DB_PATH", test_db)

    sample_report = {
        "total_files": 5,
        "total_size": 2048,
        "category_sizes": {
            "Documents": 1024,
            "Images": 1024
        }
    }

    monkeypatch.setattr(
        storage_history,
        "calculate_backup_storage",
        lambda: sample_report
    )

    storage_history.initialize_storage_history()
    storage_history.record_storage_snapshot()

    connection = sqlite3.connect(test_db)

    record = connection.execute("""
        SELECT total_files, total_size, category_sizes
        FROM storage_history
    """).fetchone()

    connection.close()

    assert record[0] == 5
    assert record[1] == 2048
    assert json.loads(record[2]) == sample_report["category_sizes"]


def test_daily_snapshot_updates_existing_record(tmp_path, monkeypatch):

    test_db = tmp_path / "test.db"
    monkeypatch.setattr(database, "DB_PATH", test_db)

    storage_history.initialize_storage_history()

    reports = [
        {
            "total_files": 5,
            "total_size": 2048,
            "category_sizes": {"Documents": 2048}
        },
        {
            "total_files": 8,
            "total_size": 4096,
            "category_sizes": {"Images": 4096}
        }
    ]

    current_report = {"value": 0}

    monkeypatch.setattr(
        storage_history,
        "calculate_backup_storage",
        lambda: reports[current_report["value"]]
    )

    storage_history.record_storage_snapshot()

    current_report["value"] = 1
    storage_history.record_storage_snapshot()

    connection = sqlite3.connect(test_db)

    records = connection.execute("""
        SELECT total_files, total_size, category_sizes
        FROM storage_history
    """).fetchall()

    connection.close()

    assert len(records) == 1
    assert records[0][0] == 8
    assert records[0][1] == 4096
    assert json.loads(records[0][2]) == {"Images": 4096}


def test_get_storage_history(tmp_path, monkeypatch):

    test_db = tmp_path / "test.db"
    monkeypatch.setattr(database, "DB_PATH", test_db)

    sample_report = {
        "total_files": 5,
        "total_size": 2048,
        "category_sizes": {"Documents": 2048}
    }

    monkeypatch.setattr(
        storage_history,
        "calculate_backup_storage",
        lambda: sample_report
    )

    storage_history.initialize_storage_history()
    storage_history.record_storage_snapshot()

    history = storage_history.get_storage_history()

    assert len(history) == 1
    assert history[0]["total_files"] == 5
    assert history[0]["total_size"] == 2048
    assert history[0]["category_sizes"] == {"Documents": 2048}


def test_calculate_storage_growth(monkeypatch):

    history = [
        {
            "date": "2026-12-10",
            "total_files": 5,
            "total_size": 1000,
            "category_sizes": {"Documents": 1000}
        },
        {
            "date": "2026-12-11",
            "total_files": 8,
            "total_size": 1500,
            "category_sizes": {"Documents": 1500}
        }
    ]

    monkeypatch.setattr(
        storage_history,
        "get_storage_history",
        lambda: history
    )

    growth = storage_history.calculate_storage_growth()

    assert growth["growth_bytes"] == 500
    assert growth["growth_percentage"] == 50.0
    assert growth["message"] == "Storage increased."
