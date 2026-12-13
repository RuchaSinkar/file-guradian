import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import file_monitor


def test_detects_duplicate_file(tmp_path, monkeypatch):
    organized = tmp_path / "organized"
    organized.mkdir()

    original = organized / "report.txt"
    original.write_text("Hello File Guardian")

    incoming = tmp_path / "incoming.txt"
    incoming.write_text("Hello File Guardian")

    file_hash = file_monitor.calculate_hash(incoming)

    monkeypatch.setattr(
        file_monitor, "ORGANIZED_FOLDER", organized
    )

    result = file_monitor.find_duplicate(incoming, file_hash)

    assert result == original


def test_does_not_detect_different_content(tmp_path, monkeypatch):
    organized = tmp_path / "organized"
    organized.mkdir()

    original = organized / "report.txt"
    original.write_text("Original content")

    incoming = tmp_path / "incoming.txt"
    incoming.write_text("Different content")

    file_hash = file_monitor.calculate_hash(incoming)

    monkeypatch.setattr(
        file_monitor, "ORGANIZED_FOLDER", organized
    )

    result = file_monitor.find_duplicate(incoming, file_hash)

    assert result is None