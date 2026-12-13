import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from file_monitor import calculate_hash


def test_same_content_produces_same_hash(tmp_path):
    file1 = tmp_path / "file1.txt"
    file2 = tmp_path / "file2.txt"

    file1.write_text("Hello File Guardian")
    file2.write_text("Hello File Guardian")

    assert calculate_hash(file1) == calculate_hash(file2)


def test_different_content_produces_different_hash(tmp_path):
    file1 = tmp_path / "file1.txt"
    file2 = tmp_path / "file2.txt"

    file1.write_text("Hello")
    file2.write_text("Hello World")

    assert calculate_hash(file1) != calculate_hash(file2)


def test_empty_file_has_hash(tmp_path):
    file = tmp_path / "empty.txt"
    file.write_text("")

    assert calculate_hash(file) is not None