import sqlite3
from database import DB_PATH


def search_files():

    keyword = input("Filename or extension (Enter to skip): ").strip()
    category = input("Category (Enter to skip): ").strip()
    status = input("Status (Enter to skip): ").strip().upper()

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    query = """
        SELECT id, filename, category, action,
               status, destination_path
        FROM file_operations
        WHERE 1=1
    """

    params = []

    if keyword:
        query += " AND filename LIKE ?"
        params.append(f"%{keyword}%")

    if category:
        query += " AND category LIKE ?"
        params.append(f"%{category}%")

    if status:
        query += " AND status = ?"
        params.append(status)

    query += " ORDER BY id DESC"

    cursor.execute(query, params)
    records = cursor.fetchall()

    connection.close()

    if not records:
        print("\nNo matching files found.")
        return

    print("\n======= SEARCH RESULTS =======")

    for record in records:
        print(f"\nID: {record[0]}")
        print(f"Filename: {record[1]}")
        print(f"Category: {record[2]}")
        print(f"Action: {record[3]}")
        print(f"Status: {record[4]}")
        print(f"Location: {record[5]}")
        print("-----------------------------")


if __name__ == "__main__":
    search_files()