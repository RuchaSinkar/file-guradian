
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import backup_storage


def test_warning_when_storage_limit_is_reached(tmp_path, monkeypatch, capsys):

    monkeypatch.setattr(
        backup_storage,
        "calculate_backup_storage",
        lambda: {
            "total_files": 5,
            "total_size": 600 * 1024 * 1024,
            "category_sizes": {}
        }
    )

    monkeypatch.setattr(
        backup_storage,
        "CONFIG",
        {"backup": {"max_storage_mb": 500}}
    )

    backup_storage.check_storage_limit()

    output = capsys.readouterr().out

    assert "WARNING" in output


def test_available_storage_is_displayed(tmp_path, monkeypatch, capsys):

    monkeypatch.setattr(
        backup_storage,
        "calculate_backup_storage",
        lambda: {
            "total_files": 2,
            "total_size": 200 * 1024 * 1024,
            "category_sizes": {}
        }
    )

    monkeypatch.setattr(
        backup_storage,
        "CONFIG",
        {"backup": {"max_storage_mb": 500}}
    )

    backup_storage.check_storage_limit()

    output = capsys.readouterr().out

    assert "Storage available: 300.00 MB" in output


def test_storage_health_levels():

    from backup_storage import get_storage_health

    assert get_storage_health(50, 100) == "HEALTHY"
    assert get_storage_health(75, 100) == "WARNING"
    assert get_storage_health(95, 100) == "CRITICAL"
    assert get_storage_health(100, 100) == "CRITICAL"

def test_storage_recommendations():

    from backup_storage import get_storage_recommendation

    assert "normally" in get_storage_recommendation("HEALTHY")
    assert "expired files" in get_storage_recommendation("WARNING")
    assert "almost full" in get_storage_recommendation("CRITICAL")
    assert "Unknown" in get_storage_recommendation("INVALID")

def test_silent_storage_check(tmp_path, monkeypatch, capsys):
    import backup_storage

    backup_folder = tmp_path / "backups"
    backup_folder.mkdir()

    monkeypatch.setattr(
        backup_storage,
        "BACKUP_FOLDER",
        backup_folder
    )

    health = backup_storage.check_storage_limit(show_details=False)

    output = capsys.readouterr().out

    assert health == "HEALTHY"
    assert output == ""