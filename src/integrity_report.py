
import sqlite3
from database import DB_PATH


def show_integrity_report():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, filename, category, destination_path, status, created_at
        FROM file_operations
        WHERE status IN ('SUCCESS', 'MODIFIED', 'DELETED')
        ORDER BY id DESC
    """)

    records = cursor.fetchall()
    connection.close()

    if not records:
        print("\nNo integrity records found.")
        return

    intact = 0
    modified = 0
    deleted = 0

    print("\n========== FILE INTEGRITY REPORT ==========")

    for record in records:

        status = record[4]

        if status == "SUCCESS":
            intact += 1
        elif status == "MODIFIED":
            modified += 1
        elif status == "DELETED":
            deleted += 1

        print(f"\nID: {record[0]}")
        print(f"Filename: {record[1]}")
        print(f"Category: {record[2]}")
        print(f"Location: {record[3]}")
        print(f"Status: {status}")
        print(f"Last Activity: {record[5]}")
        print("-------------------------------------------")

    print("\n========== SUMMARY ==========")
    print(f"Total records: {len(records)}")
    print(f"Intact: {intact}")
    print(f"Modified: {modified}")
    print(f"Deleted: {deleted}")
    print("=============================")


if __name__ == "__main__":
    show_integrity_report()
