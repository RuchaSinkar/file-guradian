
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from file_monitor import is_temporary_file


def test_tmp_file():
    assert is_temporary_file("report.tmp") is True


def test_part_file():
    assert is_temporary_file("download.part") is True


def test_crdownload_file():
    assert is_temporary_file("video.crdownload") is True


def test_download_file():
    assert is_temporary_file("file.download") is True


def test_office_temporary_file():
    assert is_temporary_file("~$report.docx") is True


def test_normal_document():
    assert is_temporary_file("report.docx") is False


def test_normal_image():
    assert is_temporary_file("photo.jpg") is False


def test_extension_case_insensitive():
    assert is_temporary_file("report.TMP") is True
