
import time
from integrity import check_integrity

CHECK_INTERVAL = 30


def start_integrity_monitor():

    print("File Integrity Monitor started.")
    print(f"Checking files every {CHECK_INTERVAL} seconds.")
    print("Press CTRL+C to stop.\n")

    try:
        while True:
            print("\nRunning integrity check...")
            check_integrity()

            print(f"\nNext check in {CHECK_INTERVAL} seconds.")
            time.sleep(CHECK_INTERVAL)

    except KeyboardInterrupt:
        print("\nIntegrity monitoring stopped.")


if __name__ == "__main__":
    start_integrity_monitor()
