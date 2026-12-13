
import sys
from pathlib import Path
# Make existing src modules importable
BASE_DIR = Path(__file__).resolve().parent
SRC_DIR = BASE_DIR / "src"
sys.path.insert(0, str(SRC_DIR))
from config import CONFIG

import sqlite3
from contextlib import asynccontextmanager
from restore import restore_file
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from backup_restore import restore_from_backup
from database import (
    DB_PATH,
    initialize_database,
    add_status_column,
    add_backup_path_column,
    initialize_backup_restore_history,
    log_backup_restoration,
)

from backup_storage import (
    calculate_backup_storage,
    check_storage_limit,
    get_storage_recommendation,
)

from storage_history import (
    initialize_storage_history,
    record_storage_snapshot,
    get_storage_history,
    calculate_storage_growth,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    add_status_column()
    add_backup_path_column()
    initialize_backup_restore_history()
    initialize_storage_history()

    # Record the current storage state when the API starts
    record_storage_snapshot()

    yield


app = FastAPI(
    title="File Guardian API",
    description="API for the File Guardian file management system",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


@app.get("/api/health")
def health():
    try:
        with get_connection() as connection:
            connection.execute("SELECT 1")

        return {
            "status": "online",
            "database": "connected",
            "message": "File Guardian API is running"
        }

    except sqlite3.Error as error:
        raise HTTPException(
            status_code=503,
            detail=f"Database connection failed: {error}"
        )


@app.get("/api/overview")
def overview():
    with get_connection() as connection:

        total = connection.execute(
            "SELECT COUNT(*) FROM file_operations"
        ).fetchone()[0]

        status_rows = connection.execute("""
            SELECT status, COUNT(*) AS count
            FROM file_operations
            GROUP BY status
        """).fetchall()

        category_rows = connection.execute("""
            SELECT category, COUNT(*) AS count
            FROM file_operations
            GROUP BY category
        """).fetchall()

        recent = connection.execute("""
            SELECT id, filename, category, action,
                   status, created_at
            FROM file_operations
            ORDER BY id DESC
            LIMIT 5
        """).fetchall()

    statuses = {
        row["status"]: row["count"]
        for row in status_rows
    }

    return {
        "total_files": total,
        "successful": statuses.get("SUCCESS", 0),
        "modified": statuses.get("MODIFIED", 0),
        "deleted": statuses.get("DELETED", 0),
        "restored": statuses.get("RESTORED", 0),
        "failed": statuses.get("FAILED", 0),
        "categories": [
            dict(row) for row in category_rows
        ],
        "recent_activity": [
            dict(row) for row in recent
        ]
    }


@app.get("/api/files")
def files(
    search: str = "",
    category: str = "",
    status: str = ""
):
    query = """
        SELECT id, filename, category, action,
               original_path, destination_path,
               status, created_at, backup_path
        FROM file_operations
        WHERE 1=1
    """

    params = []

    if search:
        query += " AND filename LIKE ?"
        params.append(f"%{search}%")

    if category:
        query += " AND category = ?"
        params.append(category)

    if status:
        query += " AND status = ?"
        params.append(status.upper())

    query += " ORDER BY id DESC"

    with get_connection() as connection:
        records = connection.execute(
            query, params
        ).fetchall()

    return [dict(row) for row in records]


@app.get("/api/history")
def history():
    with get_connection() as connection:
        records = connection.execute("""
            SELECT
                id, filename, category, action,
                original_path, destination_path,
                status, created_at
            FROM file_operations

            UNION ALL

            SELECT
                -id AS id,
                filename,
                category,
                'BACKUP_RESTORED' AS action,
                backup_path AS original_path,
                restored_path AS destination_path,
                status,
                created_at
            FROM backup_restore_history

            ORDER BY created_at DESC
        """).fetchall()

    return [dict(row) for row in records]

@app.get("/api/integrity")
def integrity():
    with get_connection() as connection:
        records = connection.execute("""
            SELECT id, filename, category,
                   destination_path, status, created_at
            FROM file_operations
            WHERE status IN ('SUCCESS', 'MODIFIED', 'DELETED')
            ORDER BY id DESC
        """).fetchall()

    result = [dict(row) for row in records]

    summary = {
        "total": len(result),
        "intact": sum(r["status"] == "SUCCESS" for r in result),
        "modified": sum(r["status"] == "MODIFIED" for r in result),
        "deleted": sum(r["status"] == "DELETED" for r in result),
    }

    return {
        "summary": summary,
        "files": result
    }


@app.get("/api/backups")
def backups():
    with get_connection() as connection:
        records = connection.execute("""
            SELECT
                f.id,
                f.filename,
                f.category,
                f.backup_path,
                f.status,
                f.created_at,
                CASE
                    WHEN EXISTS (
                        SELECT 1
                        FROM backup_restore_history h
                        WHERE h.operation_id = f.id
                          AND h.status = 'SUCCESS'
                    )
                    THEN 1
                    ELSE 0
                END AS recovered
            FROM file_operations f
            WHERE f.backup_path IS NOT NULL
            ORDER BY f.id DESC
        """).fetchall()

    result = []

    for row in records:
        item = dict(row)
        backup_path = Path(item["backup_path"])
        item["backup_exists"] = backup_path.is_file()
        item["recovered"] = bool(item["recovered"])
        result.append(item)

    storage = calculate_backup_storage()

    return {
        "total_backups": len(result),
        "intact_files": sum(r["backup_exists"] for r in result),
        "missing_files": sum(not r["backup_exists"] for r in result),
        "storage": storage,
        "backups": result
    }

@app.get("/api/storage")
def storage():
    report = calculate_backup_storage()
    health_status = check_storage_limit(show_details=False)

    record_storage_snapshot()

    history_records = get_storage_history()
    growth = calculate_storage_growth()

    current_size_mb = round(
        report["total_size"] / (1024 * 1024), 2
    )

    max_storage_mb = CONFIG["backup"]["max_storage_mb"]

    usage_percentage = round(
        (current_size_mb / max_storage_mb) * 100, 2
    ) if max_storage_mb > 0 else 0

    return {
        **report,
        "current_size_mb": current_size_mb,
        "max_storage_mb": max_storage_mb,
        "usage_percentage": usage_percentage,
        "health": health_status,
        "recommendation": get_storage_recommendation(health_status),
        "history": history_records,
        "growth": growth
    }

@app.post("/api/files/{operation_id}/restore")
def restore_file_endpoint(operation_id: int):
    result = restore_file(operation_id)

    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["message"])

    return result

@app.post("/api/backups/{operation_id}/restore")
def restore_backup_endpoint(operation_id: int):
    result = restore_from_backup(operation_id)

    if not result["success"]:
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )

    return result