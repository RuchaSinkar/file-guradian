
from config import CONFIG

print("Monitor folder:", CONFIG["folders"]["monitor"])
print("Organized folder:", CONFIG["folders"]["organized"])
print("Backup folder:", CONFIG["folders"]["backups"])
print("Check interval:", CONFIG["monitoring"]["check_interval"])
print("Stability timeout:", CONFIG["file_handling"]["stability_timeout"])
print("Hash retries:", CONFIG["file_handling"]["hash_retries"])
