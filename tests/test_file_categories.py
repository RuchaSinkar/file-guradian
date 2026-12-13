
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent / "src")
)

from file_monitor import identify_file


def test_pdf_is_document():
    assert identify_file("report.pdf") == "Documents"


def test_image_is_image():
    assert identify_file("photo.jpg") == "Images"


def test_video_is_video():
    assert identify_file("movie.mp4") == "Videos"


def test_audio_is_audio():
    assert identify_file("song.mp3") == "Audio"


def test_unknown_extension():
    assert identify_file("program.exe") == "Others"
