
import sqlite3
from pathlib import Path
from datetime import datetime, timedelta

from database import DB_PATH
from config import CONFIG


def find_expired_backups():

    retention_days = CONFIG["backup"]["retention_days"]
    cutoff_date = datetime.now() - timedelta(days=retention_days)

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, filename, backup_path, created_at
        FROM file_operations
        WHERE backup_path IS NOT NULL
    """)

    records = cursor.fetchall()
    connection.close()

    expired = []

    for record in records:
        operation_id, filename, backup_path, created_at = record

        try:
            created_date = datetime.strptime(
                created_at, "%Y-%m-%d %H:%M:%S"
            )

            if created_date < cutoff_date:
                backup = Path(backup_path)

                if backup.exists():
                    expired.append(
                        (operation_id, filename, backup)
                    )

        except (ValueError, TypeError):
            print(f"Could not read backup date for: {filename}")

    return expired


def preview_cleanup():

    expired = find_expired_backups()

    if not expired:
        print("No expired backups found.")
        return

    print("\n========== EXPIRED BACKUPS ==========")

    for operation_id, filename, backup in expired:
        print(f"ID: {operation_id}")
        print(f"File: {filename}")
        print(f"Backup: {backup}")
        print("------------------------------------")

    print(f"\nTotal expired backups: {len(expired)}")


from config import BASE_DIR

BACKUP_ROOT = (BASE_DIR / CONFIG["folders"]["backups"]).resolve()


def delete_expired_backups():

    expired = find_expired_backups()

    if not expired:
        print("No expired backups found.")
        return

    deleted = 0
    skipped = 0

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    try:
        for operation_id, filename, backup in expired:

            backup = backup.resolve()

            # Safety check: backup must be inside the backup folder.
            if not backup.is_relative_to(BACKUP_ROOT):
                print(f"Skipped unsafe path: {backup}")
                skipped += 1
                continue

            # Check whether another record still references this backup.
            cursor.execute("""
                SELECT COUNT(*)
                FROM file_operations
                WHERE backup_path = ?
                AND id != ?
            """, (str(backup), operation_id))

            references = cursor.fetchone()[0]

            if references > 0:
                print(f"Skipped shared backup: {filename}")
                skipped += 1
                continue

            try:
                if backup.is_file():
                    backup.unlink()

                    cursor.execute("""
                        UPDATE file_operations
                        SET backup_path = NULL
                        WHERE id = ?
                    """, (operation_id,))

                    connection.commit()
                    deleted += 1
                    print(f"Deleted expired backup: {filename}")

            except OSError as error:
                connection.rollback()
                print(f"Could not delete {filename}: {error}")
                skipped += 1

    finally:
        connection.close()

    print("\n========== CLEANUP SUMMARY ==========")
    print(f"Deleted: {deleted}")
    print(f"Skipped: {skipped}")


if __name__ == "__main__":

    preview_cleanup()

    choice = input("\nDelete these expired backups? (yes/no): ")

    if choice.strip().lower() == "yes":
        delete_expired_backups()
    else:
        print("Cleanup cancelled.")
