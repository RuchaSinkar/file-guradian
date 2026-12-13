
import time
from integrity import check_integrity
from backup_integrity import check_backup_integrity
from config import CONFIG
from backup_storage import check_storage_limit,get_storage_recommendation

CHECK_INTERVAL = CONFIG["monitoring"]["check_interval"]

def start_guardian_monitor():
    previous_storage_health = None
    print("======================================")
    print("       FILE GUARDIAN MONITOR")
    print("======================================")
    print(f"Monitoring interval: {CHECK_INTERVAL} seconds")
    print("Press CTRL+C to stop.")

    try:

        while True:

            print("\n\n========== FILE INTEGRITY ==========")
            check_integrity()

            print("\n\n========== BACKUP INTEGRITY ==========")
            check_backup_integrity()
            current_storage_health = check_storage_limit(show_details=False)

            if current_storage_health != previous_storage_health:
                print(f"\nSTORAGE STATUS CHANGED: {current_storage_health}")
                print(
                    get_storage_recommendation(current_storage_health)
                )
                previous_storage_health = current_storage_health

            print(f"\nNext scan in {CHECK_INTERVAL} seconds.")

            time.sleep(CHECK_INTERVAL)

    except KeyboardInterrupt:
        print("\nGuardian monitoring stopped.")


if __name__ == "__main__":
    start_guardian_monitor()
