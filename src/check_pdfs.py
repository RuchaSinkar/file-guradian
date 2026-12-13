
from pathlib import Path
import hashlib

BASE_DIR = Path(__file__).resolve().parent.parent
PDF_FOLDER = BASE_DIR / "organized"

for file in PDF_FOLDER.rglob("*.pdf"):

    sha256 = hashlib.sha256()

    with open(file, "rb") as f:
        while chunk := f.read(4096):
            sha256.update(chunk)

    print(f"\nFile: {file.name}")
    print(f"Size: {file.stat().st_size} bytes")
    print(f"SHA-256: {sha256.hexdigest()}")
