
import sqlite3
import shutil
from pathlib import Path

from database import DB_PATH


def show_restorable_files():
    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT id, filename, category, destination_path
            FROM file_operations
            WHERE status = 'SUCCESS'
            ORDER BY id DESC
        """)

        records = cursor.fetchall()

    return records


def restore_file(operation_id):
    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT original_path, destination_path, status
            FROM file_operations
            WHERE id = ?
        """, (operation_id,))

        record = cursor.fetchone()

        if record is None:
            return {"success": False, "message": "Operation not found."}

        original_path, destination_path, status = record

        if status != "SUCCESS":
            return {
                "success": False,
                "message": "Cannot restore an unsuccessful operation."
            }

        original = Path(original_path)
        destination = Path(destination_path)

        if not destination.is_file():
            return {
                "success": False,
                "message": "Organized file does not exist."
            }

        if original.exists():
            original = get_unique_path(original)

        try:
            original.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(destination), str(original))

            cursor.execute("""
                UPDATE file_operations
                SET status = 'RESTORED'
                WHERE id = ?
            """, (operation_id,))

        except OSError as error:
            return {
                "success": False,
                "message": f"Restoration failed: {error}"
            }

    return {
        "success": True,
        "message": "File restored successfully.",
        "restored_path": str(original)
    }


def get_unique_path(path):
    if not path.exists():
        return path

    counter = 1

    while True:
        new_path = path.parent / f"{path.stem}_{counter}{path.suffix}"

        if not new_path.exists():
            return new_path

        counter += 1


if __name__ == "__main__":
    records = show_restorable_files()

    if not records:
        print("No files available for restoration.")
    else:
        for record in records:
            print(record)

        operation_id = input("Enter operation ID to restore (or 0 to exit): ")

        if operation_id != "0":
            print(restore_file(int(operation_id)))
