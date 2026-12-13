
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "file_guardian.db"


from contextlib import contextmanager



@contextmanager
def get_db_connection():

    connection = sqlite3.connect(DB_PATH)

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def initialize_database():

    with get_db_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS file_operations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                original_path TEXT NOT NULL,
                destination_path TEXT NOT NULL,
                category TEXT NOT NULL,
                file_hash TEXT NOT NULL,
                action TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'SUCCESS',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

    print("Database initialized successfully!")


def add_status_column():

    with get_db_connection() as connection:

        cursor = connection.cursor()

        columns = [
            row[1] for row in cursor.execute(
                "PRAGMA table_info(file_operations)"
            )
        ]

        if "status" not in columns:
            cursor.execute("""
                ALTER TABLE file_operations
                ADD COLUMN status TEXT NOT NULL DEFAULT 'SUCCESS'
            """)


def log_file_operation(
    filename, original_path, destination_path,
    category, file_hash, action, status="SUCCESS",
    backup_path=None
):

    with get_db_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO file_operations
            (filename, original_path, destination_path,
             category, file_hash, action, status, backup_path)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            filename,
            str(original_path),
            str(destination_path),
            category,
            file_hash,
            action,
            status,
            str(backup_path) if backup_path else None
        ))

        connection.commit()



def view_file_history():

    with get_db_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT id, filename, category, action,
                   original_path, destination_path,
                   status, created_at
            FROM file_operations
            ORDER BY id DESC
        """)

        records = cursor.fetchall()

    if not records:
        print("No file operations recorded yet.")
        return

    print("\n========= FILE GUARDIAN HISTORY =========")

    for record in records:
        print(f"ID: {record[0]}")
        print(f"Filename: {record[1]}")
        print(f"Category: {record[2]}")
        print(f"Action: {record[3]}")
        print(f"Original: {record[4]}")
        print(f"Destination: {record[5]}")
        print(f"Status: {record[6]}")
        print(f"Time: {record[7]}")
        print("---------------------------------------")


def add_backup_path_column():

    with get_db_connection() as connection:

        cursor = connection.cursor()

        columns = [
            row[1] for row in cursor.execute(
                "PRAGMA table_info(file_operations)"
            )
        ]

        if "backup_path" not in columns:
            cursor.execute("""
                ALTER TABLE file_operations
                ADD COLUMN backup_path TEXT
            """)


def is_file_already_processed(file_path):

    with get_db_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT COUNT(*)
            FROM file_operations
            WHERE original_path = ?
            AND status IN ('SUCCESS', 'MODIFIED')
        """, (str(file_path),))

        count = cursor.fetchone()[0]

        return count > 0


def initialize_backup_restore_history():

    with get_db_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS backup_restore_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                operation_id INTEGER NOT NULL,
                filename TEXT NOT NULL,
                category TEXT,
                backup_path TEXT NOT NULL,
                restored_path TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'SUCCESS',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)


def log_backup_restoration(
    operation_id,
    filename,
    category,
    backup_path,
    restored_path
):

    with get_db_connection() as connection:
        connection.execute("""
            INSERT INTO backup_restore_history (
                operation_id,
                filename,
                category,
                backup_path,
                restored_path,
                status
            )
            VALUES (?, ?, ?, ?, ?, 'SUCCESS')
        """, (
            operation_id,
            filename,
            category,
            str(backup_path),
            str(restored_path)
        ))

if __name__ == "__main__":

    with get_db_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("SELECT COUNT(*) FROM file_operations")

        result = cursor.fetchone()

        print("Total file operations:", result[0])