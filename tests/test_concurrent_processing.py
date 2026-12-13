
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import file_monitor


def test_same_file_is_not_processed_twice(tmp_path, monkeypatch):
    file = tmp_path / "report.txt"
    file.write_text("Test content")

    processing_count = 0
    count_lock = threading.Lock()

    def fake_process():
        nonlocal processing_count
        with count_lock:
            processing_count += 1
        time.sleep(0.2)

    monkeypatch.setattr(file_monitor, "is_temporary_file", lambda _: False)
    monkeypatch.setattr(file_monitor, "wait_until_file_is_ready", lambda _: True)
    monkeypatch.setattr(file_monitor, "calculate_hash_with_retry", fake_process)

    # Hold the file lock by simulating an existing processing operation.
    file_key = str(file.resolve())

    with file_monitor.processing_lock:
        file_monitor.processing_files.add(file_key)

    try:
        file_monitor.organize_file(file)
        assert processing_count == 0
    finally:
        with file_monitor.processing_lock:
            file_monitor.processing_files.discard(file_key)


def test_processing_set_is_cleaned_after_completion(tmp_path, monkeypatch):
    file = tmp_path / "report.txt"
    file.write_text("Test content")

    monkeypatch.setattr(file_monitor, "is_temporary_file", lambda _: True)

    file_monitor.organize_file(file)

    assert str(file.resolve()) not in file_monitor.processing_files
