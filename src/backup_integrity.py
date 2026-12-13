
import sqlite3
import hashlib
from pathlib import Path
from database import DB_PATH


def calculate_hash(file_path):

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def check_backup_integrity():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, filename, backup_path, file_hash
        FROM file_operations
        WHERE backup_path IS NOT NULL
        ORDER BY id DESC
    """)

    records = cursor.fetchall()

    intact = 0
    missing = 0
    corrupted = 0

    print("\n========== BACKUP INTEGRITY CHECK ==========")

    for record in records:

        operation_id, filename, backup_path, original_hash = record
        backup = Path(backup_path)

        if not backup.exists():

            print(f"\n[MISSING BACKUP] {filename}")
            missing += 1

        else:

            try:
                backup_hash = calculate_hash(backup)

                if backup_hash == original_hash:
                    print(f"\n[BACKUP INTACT] {filename}")
                    intact += 1

                else:
                    print(f"\n[BACKUP CORRUPTED] {filename}")
                    corrupted += 1

            except OSError as error:
                print(f"\n[ERROR] {filename}: {error}")

    print("\n========== SUMMARY ==========")
    print(f"Total backups: {len(records)}")
    print(f"Intact: {intact}")
    print(f"Missing: {missing}")
    print(f"Corrupted: {corrupted}")
    print("=============================")

    connection.close()


if __name__ == "__main__":
    check_backup_integrity()
