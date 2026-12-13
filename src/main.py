
from pathlib import Path

from config import CONFIG, BASE_DIR
from file_monitor import start_monitoring

from database import (
    initialize_database,
    add_status_column,
    add_backup_path_column
)

TEST_FOLDER = BASE_DIR / CONFIG["folders"]["monitor"]

TEST_FOLDER.mkdir(parents=True, exist_ok=True)

initialize_database()
add_status_column()
add_backup_path_column()

start_monitoring(TEST_FOLDER)
