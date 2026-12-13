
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


def check_integrity():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, filename, destination_path, file_hash, status
        FROM file_operations
        WHERE status IN ('SUCCESS','MODIFIED','DELETED')
        ORDER BY id DESC
    """)

    records = cursor.fetchall()

    if not records:
        print("\nNo files available for integrity checking.")
        connection.close()
        return

    print("\n========== FILE INTEGRITY REPORT ==========")
    intact_count = 0
    modified_count = 0
    deleted_count = 0
    error_count = 0
    for record in records:
        
        operation_id, filename, destination, original_hash, status = record
        file_path = Path(destination)

        if not file_path.exists():

            new_status = "DELETED"
            deleted_count+=1
            print(f"\n[DELETED] {filename}")

        else:
            try:
                current_hash = calculate_hash(file_path)

                if current_hash == original_hash:
                    new_status = "SUCCESS"
                    intact_count+=1
                    print(f"\n[INTACT] {filename}")

                else:
                    new_status = "MODIFIED"
                    modified_count+=1
                    print(f"\n[MODIFIED] {filename}")

            except OSError as error:
                error_count+=1
                print(f"\n[ERROR] {filename}: {error}")
                continue

        cursor.execute("""
            UPDATE file_operations
            SET status = ?
            WHERE id = ?
        """, (new_status, operation_id))

    connection.commit()
    connection.close()

    print("\n========== INTEGRITY SUMMARY ==========")
    print(f"Total files checked: {len(records)}")
    print(f"Intact files: {intact_count}")
    print(f"Modified files: {modified_count}")
    print(f"Deleted files: {deleted_count}")
    print(f"Errors: {error_count}")
    print("=======================================")
    print("\nIntegrity check completed.")


if __name__ == "__main__":
    check_integrity()
