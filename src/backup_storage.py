
from pathlib import Path
from config import CONFIG, BASE_DIR


BACKUP_FOLDER = BASE_DIR / CONFIG["folders"]["backups"]



def calculate_backup_storage():
    largest_files = []
    total_size = 0
    total_files = 0
    category_sizes = {}

    if not BACKUP_FOLDER.exists():
        return {
            "total_files": 0,
            "total_size": 0,
            "category_sizes": {},
            "largest_files": []
        }

    for file_path in BACKUP_FOLDER.rglob("*"):

        if not file_path.is_file():
            continue

        try:
            size = file_path.stat().st_size

            largest_files.append({
                "name": file_path.name,
                "size": size,
                "path": str(file_path)
            })
            total_size += size
            total_files += 1

            category = file_path.parent.name

            category_sizes[category] = (
                category_sizes.get(category, 0) + size
            )

        except OSError as error:
            print(f"Could not read {file_path.name}: {error}")

    largest_files.sort(key=lambda file: file["size"], reverse=True)

    category_percentages = {}

    if total_size > 0:
        for category, size in category_sizes.items():
            category_percentages[category] = round(
                (size / total_size) * 100, 2
            )
    
    return {
        "total_files": total_files,
        "total_size": total_size,
        "category_sizes": category_sizes,
        "largest_files": largest_files[:5],
        "category_percentages": category_percentages
    }

def create_storage_bar(percentage, width=30):
    filled = int(width * percentage / 100)
    empty = width - filled

    return f"[{'#' * filled}{'-' * empty}]"


def get_backup_storage():

    report = calculate_backup_storage()

    print("\n========== BACKUP STORAGE REPORT ==========")

    print(f"Total backup files: {report['total_files']}")
    print(
        f"Total storage: "
        f"{report['total_size'] / (1024 * 1024):.2f} MB"
    )

    print("\nStorage by category:")

    for category, size in sorted(report["category_sizes"].items()):
        percentage = report["category_percentages"][category]
        bar = create_storage_bar(percentage)

        print(
            f"{category:<15}: "
            f"{bar}"
            f"{size / (1024 * 1024):.2f} MB "
            f"({percentage}% of total storage)"
        )

        print("\nLargest backup files:")

    if not report["largest_files"]:
        print("No backup files found.")

    for file in report["largest_files"]:
        size_mb = file["size"] / (1024 * 1024)

        print(f"{file['name']} - {size_mb:.4f} MB")

def get_storage_health(current_size_mb, limit_mb):

    if current_size_mb >= limit_mb * 0.9:
        return "CRITICAL"

    elif current_size_mb >= limit_mb * 0.7:
        return "WARNING"

    return "HEALTHY"

def get_storage_recommendation(health):

    recommendations = {
        "HEALTHY": "Backup storage is operating normally.",
        "WARNING": "Review old backups and consider cleaning expired files.",
        "CRITICAL": "Storage is almost full. Clean expired backups or increase the storage limit."
    }

    return recommendations.get(
        health,
        "Unknown storage health status."
    )

def check_storage_limit(show_details=True):

    report = calculate_backup_storage()

    current_size_mb = report["total_size"] / (1024 * 1024)
    limit_mb = CONFIG["backup"]["max_storage_mb"]

    health = get_storage_health(current_size_mb, limit_mb)
    if show_details:
        print("\n========== STORAGE LIMIT CHECK ==========")
        print(f"Current storage: {current_size_mb:.2f} MB")
        print(f"Storage limit: {limit_mb} MB")
        print(f"Storage health: {health}")
        recommendation = get_storage_recommendation(health)
        print(f"Recommendation: {recommendation}")
        
        if current_size_mb >= limit_mb:
            print("WARNING: Backup storage limit reached!")
        else:
            remaining = limit_mb - current_size_mb
            print(f"Storage available: {remaining:.2f} MB")

    return health


if __name__ == "__main__":
    get_backup_storage()
    check_storage_limit()
