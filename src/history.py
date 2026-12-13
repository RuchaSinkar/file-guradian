
import sqlite3
from pathlib import Path
from database import DB_PATH


def show_history():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    # Fetch all file records
    cursor.execute("""
        SELECT id, filename, category, action,
               original_path, destination_path,
               status, created_at
        FROM file_operations
        ORDER BY id DESC
    """)

    records = cursor.fetchall()

    # Check whether SUCCESS files still exist
    for record in records:

        operation_id = record[0]
        destination_path = Path(record[5])
        status = record[6]

        if status == "SUCCESS" and not destination_path.exists():

            cursor.execute("""
                UPDATE file_operations
                SET status = 'DELETED'
                WHERE id = ?
            """, (operation_id,))

        elif status == "RESTORED" and not Path(record[4]).exists():

            cursor.execute("""
                UPDATE file_operations
                SET status = 'DELETED'
                WHERE id = ?
            """, (operation_id,))

    connection.commit()

    # Fetch updated records
    cursor.execute("""
        SELECT id, filename, category, action,
               original_path, destination_path,
               status, created_at
        FROM file_operations
        ORDER BY id DESC
    """)

    records = cursor.fetchall()
    connection.close()

    if not records:
        print("\nNo file activity found.")
        return

    print("\n========== FILE GUARDIAN HISTORY ==========")

    for record in records:
        print(f"\nID: {record[0]}")
        print(f"Filename: {record[1]}")
        print(f"Category: {record[2]}")
        print(f"Action: {record[3]}")
        print(f"Original Location: {record[4]}")
        print(f"Destination: {record[5]}")
        print(f"Status: {record[6]}")
        print(f"Date: {record[7]}")
        print("-------------------------------------------")


if __name__ == "__main__":
    show_history()
