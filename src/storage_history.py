import json
from datetime import date
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from database import get_db_connection
from backup_storage import calculate_backup_storage

def initialize_storage_history():

    with get_db_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS storage_history (
                snapshot_date TEXT PRIMARY KEY,
                total_files INTEGER NOT NULL,
                total_size INTEGER NOT NULL,
                category_sizes TEXT NOT NULL
            )
        """)


def record_storage_snapshot():

    report = calculate_backup_storage()

    with get_db_connection() as connection:
        connection.execute("""
            INSERT OR REPLACE INTO storage_history
            (snapshot_date, total_files, total_size, category_sizes)
            VALUES (?, ?, ?, ?)
        """, (
            date.today().isoformat(),
            report["total_files"],
            report["total_size"],
            json.dumps(report["category_sizes"])
        ))

    print("Storage snapshot recorded successfully.")


def get_storage_history():

    with get_db_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT snapshot_date, total_files, total_size, category_sizes
            FROM storage_history
            ORDER BY snapshot_date ASC
        """)

        records = cursor.fetchall()

    history = []

    for record in records:
        history.append({
            "date": record[0],
            "total_files": record[1],
            "total_size": record[2],
            "category_sizes": json.loads(record[3])
        })

    return history

def calculate_storage_growth():

    history = get_storage_history()

    if len(history) < 2:
        return {
            "growth_bytes": 0,
            "growth_percentage": 0,
            "message": "Not enough historical data."
        }

    previous = history[-2]["total_size"]
    current = history[-1]["total_size"]

    growth = current - previous

    if previous > 0:
        percentage = (growth / previous) * 100
    else:
        percentage = 100 if current > 0 else 0

    return {
        "previous_size": previous,
        "current_size": current,
        "growth_bytes": growth,
        "growth_percentage": round(percentage, 2),
        "message": (
            "Storage increased."
            if growth > 0
            else "Storage decreased."
            if growth < 0
            else "Storage remained unchanged."
        )
    }