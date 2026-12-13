import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from utils import get_unique_path


def test_returns_original_path_if_available(tmp_path):
    file = tmp_path / "report.txt"

    result = get_unique_path(file)

    assert result == file


def test_generates_new_name_if_file_exists(tmp_path):
    file = tmp_path / "report.txt"
    file.write_text("Existing file")

    result = get_unique_path(file)

    assert result == tmp_path / "report_1.txt"


def test_generates_next_available_name(tmp_path):
    (tmp_path / "report.txt").write_text("First")
    (tmp_path / "report_1.txt").write_text("Second")

    result = get_unique_path(tmp_path / "report.txt")

    assert result == tmp_path / "report_2.txt"