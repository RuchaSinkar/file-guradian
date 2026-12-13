
import sqlite3
import shutil
from pathlib import Path

from database import DB_PATH
from utils import get_unique_path
from database import log_backup_restoration

def show_backups():
    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT id, filename, category, backup_path, status
            FROM file_operations
            WHERE backup_path IS NOT NULL
            ORDER BY id DESC
        """)

        return cursor.fetchall()


def restore_from_backup(operation_id):
    try:
        with sqlite3.connect(DB_PATH) as connection:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT filename, destination_path, backup_path, status
                FROM file_operations
                WHERE id = ?
            """, (operation_id,))

            record = cursor.fetchone()

            if not record:
                return {
                    "success": False,
                    "message": "Operation not found."
                }

            filename, destination, backup, status = record

            destination = Path(destination)
            backup = Path(backup)

            if not backup.is_file():
                return {
                    "success": False,
                    "message": "Backup file does not exist."
                }

            destination.parent.mkdir(parents=True, exist_ok=True)

            if destination.exists():
                destination = get_unique_path(destination)

            shutil.copy2(backup, destination)

            cursor.execute("""
                SELECT category FROM file_operations WHERE id = ?
            """, (operation_id,))

            category = cursor.fetchone()[0]

            log_backup_restoration(
                operation_id,
                filename,
                category,
                backup,
                destination
            )

        return {
            "success": True,
            "message": f"{filename} recovered successfully.",
            "restored_path": str(destination)
        }

    except OSError as error:
        return {
            "success": False,
            "message": f"Backup restoration failed: {error}"
        }


if __name__ == "__main__":
    backups = show_backups()

    if not backups:
        print("No backups found.")
    else:
        for record in backups:
            print(record)

        operation_id = input("Enter operation ID to recover (0 to exit): ")

        if operation_id.isdigit() and operation_id != "0":
            print(restore_from_backup(int(operation_id)))
