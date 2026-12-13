from utils import get_unique_path
from database import initialize_database, log_file_operation, is_file_already_processed
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from pathlib import Path
import shutil
import hashlib,time 
from config import CONFIG, BASE_DIR
import threading

ORGANIZED_FOLDER = BASE_DIR / CONFIG["folders"]["organized"]
BACKUP_FOLDER = BASE_DIR / CONFIG["folders"]["backups"]

STABILITY_TIMEOUT = CONFIG["file_handling"]["stability_timeout"]
HASH_RETRIES = CONFIG["file_handling"]["hash_retries"]

processing_lock = threading.Lock()
processing_files = set()

FILE_CATEGORIES = {
    ".pdf": "Documents",
    ".doc": "Documents",
    ".docx": "Documents",
    ".txt": "Documents",
    ".xlsx": "Documents",
    ".csv": "Documents",
    ".pptx": "Documents",

    ".jpg": "Images",
    ".jpeg": "Images",
    ".png": "Images",
    ".gif": "Images",
    ".webp": "Images",

    ".mp4": "Videos",
    ".mkv": "Videos",
    ".mov": "Videos",
    ".avi": "Videos",

    ".mp3": "Audio",
    ".wav": "Audio",
    ".m4a": "Audio",

    ".zip": "Archives",
    ".rar": "Archives",
    ".7z": "Archives",
    ".tar": "Archives",
}


def identify_file(file_path):
    extension = Path(file_path).suffix.lower()
    return FILE_CATEGORIES.get(extension, "Others")


def calculate_hash(file_path):

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:

        while chunk := file.read(4096):
            sha256.update(chunk)

    return sha256.hexdigest()


def find_duplicate(file_path,incoming_hash):

    incoming_file = Path(file_path)
    incoming_size = incoming_file.stat().st_size

    if not ORGANIZED_FOLDER.exists():
        return None

    for existing_file in ORGANIZED_FOLDER.rglob("*"):

        if not existing_file.is_file():
            continue

        # Ignore files with different extensions
        if existing_file.suffix.lower() != incoming_file.suffix.lower():
            continue

        # Quick check: compare file sizes
        if existing_file.stat().st_size != incoming_size:
            continue

        # Accurate check: compare SHA-256 hashes
        existing_hash = calculate_hash(existing_file)

        if existing_hash == incoming_hash:
            return existing_file

    return None


def wait_until_file_is_ready(
    file_path,
    checks=3,
    interval=1,
    timeout=STABILITY_TIMEOUT
):
    file_path = Path(file_path)
    previous_size = -1
    stable_count = 0
    start_time = time.time()

    while time.time() - start_time < timeout:

        try:
            current_size = file_path.stat().st_size

            if current_size == previous_size:
                stable_count += 1
            else:
                stable_count = 0

            previous_size = current_size

            if stable_count >= checks:
                return True

        except OSError:
            stable_count = 0

        time.sleep(interval)

    return False

TEMP_EXTENSIONS = {
    ".tmp",
    ".part",
    ".crdownload",
    ".download",
}

def is_temporary_file(file_path):

    file = Path(file_path)

    # Check temporary extensions
    if file.suffix.lower() in TEMP_EXTENSIONS:
        return True

    # Check temporary Microsoft Office files
    if file.name.startswith("~$"):
        return True

    return False



def calculate_hash_with_retry(file_path, retries=HASH_RETRIES):

    for attempt in range(1, retries + 1):

        try:
            file_hash = calculate_hash(file_path)
            return file_hash

        except OSError as error:

            print(
                f"Attempt {attempt} failed for "
                f"{Path(file_path).name}: {error}"
            )

            if attempt < retries:
                time.sleep(attempt)

    return None



def perform_with_retry(operation, *args, retries=3):

    for attempt in range(1, retries + 1):

        try:
            operation(*args)
            return True

        except OSError as error:

            print(
                f"Attempt {attempt} failed: {error}"
            )

            if attempt < retries:
                time.sleep(attempt)

    return False


def log_failed_operation(source, category, error):

    try:
        log_file_operation(
            source.name,
            source,
            source,
            category,
            "UNAVAILABLE",
            "FAILED",
            "FAILED"
        )

        print(f"Failure recorded in database: {source.name}")

    except Exception as db_error:
        print(f"Could not record failure: {db_error}")

    print(f"Reason: {error}")


def organize_file(file_path):

    source = Path(file_path)
    file_key = str(source.resolve())

    with processing_lock:
        if file_key in processing_files:
            print(f"Already processing: {source.name}")
            return

        processing_files.add(file_key)

    try:
        if is_file_already_processed(source):
            print(f"Already processed: {source.name}")
            return
        
        if is_temporary_file(source):
            print(f"Ignoring temporary file: {source.name}")
            return

        if not wait_until_file_is_ready(source):
            print(f"File is not ready: {source.name}")
            return

        file_hash = calculate_hash_with_retry(source)

        if file_hash is None:
            print(f"Could not read file after retries: {source.name}")
            log_file_operation(
                source.name,
                source,
                source,
                "Unknown",
                "UNAVAILABLE",
                "FAILED",
                "FAILED"
            )
            return

        duplicate = find_duplicate(source, file_hash)

        if duplicate:
            category = "Duplicates"
            action = "DUPLICATE"
            print(f"Duplicate detected: {source.name}")
        else:
            category = identify_file(source)
            action = "UNIQUE"
            print(f"New unique file: {source.name}")

        category_folder = ORGANIZED_FOLDER / category
        category_folder.mkdir(parents=True, exist_ok=True)

        destination = get_unique_path(category_folder / source.name)

        backup_category_folder = BACKUP_FOLDER / category
        backup_category_folder.mkdir(parents=True, exist_ok=True)

        backup_destination = get_unique_path(
            backup_category_folder / source.name
        )
        backup_success = perform_with_retry(
            shutil.copy2,
            source,
            backup_destination
        )

        if not backup_success:
            log_failed_operation(
                source,
                category,
                "Backup creation failed after retries"
            )
            return
        print(f"Backup created: {backup_destination}")

        move_success = perform_with_retry(
            shutil.move,
            str(source),
            str(destination)
        )

        if not move_success:
            log_failed_operation(
                source,
                category,
                "File movement failed after retries"
            )
            return
        try:
            log_file_operation(
                source.name,
                source,
                destination,
                category,
                file_hash,
                action,
                backup_path=backup_destination
            )
        except Exception as error:
            print(f"Database logging failed: {error}")

            try:
                shutil.move(str(destination), str(source))
                print(f"Original file restored: {source.name}")

            except OSError as rollback_error:
                print(f"Rollback failed: {rollback_error}")
                print(f"File remains at: {destination}")

            return

        print(f"File organized: {destination}")

    except Exception as error:
        print(f"Could not process {source.name}: {error}")

    finally:
        with processing_lock:
            processing_files.discard(file_key)


class FileHandler(FileSystemEventHandler):

    def on_created(self, event):

        if not event.is_directory:

            print(f"\nNew file detected: {Path(event.src_path).name}")

            organize_file(event.src_path)


def start_monitoring(folder):

    event_handler = FileHandler()

    observer = Observer()

    observer.schedule(
        event_handler,
        folder,
        recursive=True
    )

    observer.start()

    print(f"Monitoring folder: {folder}")

    try:

        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        observer.stop()

    observer.join()
