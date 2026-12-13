
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import file_monitor


def test_stable_file_is_ready(tmp_path, monkeypatch):
    file = tmp_path / "report.txt"
    file.write_text("Stable content")

    monkeypatch.setattr(file_monitor.time, "sleep", lambda _: None)

    result = file_monitor.wait_until_file_is_ready(
        file, checks=3, interval=0, timeout=5
    )

    assert result is True


def test_missing_file_is_not_ready(tmp_path, monkeypatch):
    file = tmp_path / "missing.txt"

    current_time = [0]

    def fake_time():
        current_time[0] += 0.5
        return current_time[0]

    monkeypatch.setattr(file_monitor.time, "time", fake_time)
    monkeypatch.setattr(file_monitor.time, "sleep", lambda _: None)

    result = file_monitor.wait_until_file_is_ready(
        file, interval=0, timeout=2
    )

    assert result is False


def test_continuously_changing_file_times_out(
    tmp_path, monkeypatch
):
    file = tmp_path / "changing.txt"
    file.write_text("Initial")

    current_time = [0]
    file_size = [0]

    def fake_time():
        current_time[0] += 0.5
        return current_time[0]

    def fake_stat(self):
        file_size[0] += 1
        return SimpleNamespace(st_size=file_size[0])

    monkeypatch.setattr(file_monitor.time, "time", fake_time)
    monkeypatch.setattr(file_monitor.time, "sleep", lambda _: None)
    monkeypatch.setattr(Path, "stat", fake_stat)

    result = file_monitor.wait_until_file_is_ready(
        file, interval=0, timeout=2
    )

    assert result is False
