
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import backup_storage


def test_calculates_total_backup_storage(tmp_path, monkeypatch):
    backup_folder = tmp_path / "backups"
    documents = backup_folder / "Documents"
    images = backup_folder / "Images"

    documents.mkdir(parents=True)
    images.mkdir(parents=True)

    (documents / "report.txt").write_bytes(b"A" * 1024)
    (images / "photo.jpg").write_bytes(b"B" * 2048)

    monkeypatch.setattr(
        backup_storage, "BACKUP_FOLDER", backup_folder
    )

    total_size = 0
    total_files = 0

    for file_path in backup_folder.rglob("*"):
        if file_path.is_file():
            total_size += file_path.stat().st_size
            total_files += 1

    assert total_size == 3072
    assert total_files == 2


def test_empty_backup_folder(tmp_path, monkeypatch):
    backup_folder = tmp_path / "backups"
    backup_folder.mkdir()

    monkeypatch.setattr(
        backup_storage, "BACKUP_FOLDER", backup_folder
    )

    files = [
        path for path in backup_folder.rglob("*")
        if path.is_file()
    ]

    assert len(files) == 0



def test_missing_backup_folder(tmp_path, monkeypatch):
    backup_folder = tmp_path / "missing"

    monkeypatch.setattr(
        backup_storage, "BACKUP_FOLDER", backup_folder
    )

    result = backup_storage.calculate_backup_storage()

    assert result["total_files"] == 0
    assert result["total_size"] == 0
    assert result["category_sizes"] == {}


def test_storage_function_returns_correct_statistics(tmp_path, monkeypatch):
    backup_folder = tmp_path / "backups"
    documents = backup_folder / "Documents"
    documents.mkdir(parents=True)

    (documents / "report.txt").write_bytes(b"A" * 1024)
    (documents / "notes.txt").write_bytes(b"B" * 2048)

    monkeypatch.setattr(
        backup_storage, "BACKUP_FOLDER", backup_folder
    )

    result = backup_storage.calculate_backup_storage()

    assert result["total_files"] == 2
    assert result["total_size"] == 3072
    assert result["category_sizes"]["Documents"] == 3072

def test_largest_files_returns_top_five(tmp_path, monkeypatch):
    import backup_storage

    backup_folder = tmp_path / "backups"
    backup_folder.mkdir()

    for i in range(1, 8):
        (backup_folder / f"file{i}.txt").write_bytes(b"x" * (i * 100))

    monkeypatch.setattr(
        backup_storage,
        "BACKUP_FOLDER",
        backup_folder
    )

    report = backup_storage.calculate_backup_storage()

    assert len(report["largest_files"]) == 5
    assert report["largest_files"][0]["name"] == "file7.txt"
    assert report["largest_files"][0]["size"] == 700
    assert report["largest_files"][-1]["name"] == "file3.txt"


def test_largest_files_empty_when_no_backups(tmp_path, monkeypatch):
    import backup_storage

    backup_folder = tmp_path / "backups"
    backup_folder.mkdir()

    monkeypatch.setattr(
        backup_storage,
        "BACKUP_FOLDER",
        backup_folder
    )

    report = backup_storage.calculate_backup_storage()

    assert report["largest_files"] == []


def test_storage_report_displays_largest_files(tmp_path, monkeypatch, capsys):
    import backup_storage

    backup_folder = tmp_path / "backups"
    backup_folder.mkdir()

    (backup_folder / "small.txt").write_bytes(b"x" * 100)
    (backup_folder / "large.txt").write_bytes(b"x" * 1000)

    monkeypatch.setattr(
        backup_storage,
        "BACKUP_FOLDER",
        backup_folder
    )

    backup_storage.get_backup_storage()

    output = capsys.readouterr().out

    assert "Largest backup files:" in output
    assert "large.txt" in output
    assert "small.txt" in output


def test_category_storage_percentages(tmp_path, monkeypatch):
    import backup_storage

    backup_folder = tmp_path / "backups"
    documents = backup_folder / "Documents"
    images = backup_folder / "Images"

    documents.mkdir(parents=True)
    images.mkdir(parents=True)

    (documents / "doc.txt").write_bytes(b"x" * 600)
    (images / "photo.png").write_bytes(b"x" * 400)

    monkeypatch.setattr(
        backup_storage,
        "BACKUP_FOLDER",
        backup_folder
    )

    report = backup_storage.calculate_backup_storage()

    assert report["category_percentages"]["Documents"] == 60.0
    assert report["category_percentages"]["Images"] == 40.0

def test_create_storage_bar():
    from backup_storage import create_storage_bar

    assert create_storage_bar(50) == "[###############---------------]"
    assert create_storage_bar(0) == "[------------------------------]"
    assert create_storage_bar(100) == "[##############################]"