# File Guardian

### Automated File Organization, Backup & Integrity Monitoring System

File Guardian is a Python-based file management system that automatically organizes files, detects duplicates, creates backups and monitors file integrity. It also provides a React dashboard to manage files, track activity and analyze storage usage.

## Features

- **Automatic File Organization:** Monitors a directory and categorizes files based on their extensions.
- **Duplicate Detection:** Uses SHA-256 hashing to identify exact duplicate files.
- **Automatic Backups:** Creates separate backup copies before organizing files.
- **File Restoration:** Restores organized files to their original locations.
- **Backup Recovery:** Recovers modified or deleted files using backup copies.
- **Integrity Monitoring:** Detects modified, deleted and unchanged files.
- **Backup Integrity:** Identifies missing or corrupted backups.
- **Activity History:** Maintains a record of file operations using SQLite.
- **Backup Management:** Supports retention policies and cleanup of expired backups.
- **Storage Analytics:** Tracks storage consumption, category distribution, storage growth and capacity limits.

## Dashboard

Built with React and Vite, the dashboard contains six pages:

Overview - File Statistics and recent activity.
File Management - Search, filter and restore files.
Activity History - View file operations and recovery history.
Integrity Monitor - Track file integrity.
Backup Manager - Manage and restore backups.
Storage Analytics - Monitor backup storage and growth.

## Technology Stack

- **Language:** Python
- **Backend:** FastAPI
- **Frontend:** React.js, Vite
- **Database:** SQLite
- **File Monitoring:** Watchdog
- **Hashing:** SHA-256 (hashlib)
- **Charts:** Recharts
- **Icons:** Lucide React
- **Testing:** Pytest
- **Version Control:** Git and GitHub

## Project Structure

```text
file-guardian/
│
├── api.py
├── config.json
├── requirements.txt
├── src/
├── tests/
│
└── frontend/
    ├── src/
    │   ├── components/
    │   ├── layouts/
    │   ├── pages/
    │   └── services/
    ├── package.json
    └── package-lock.json
```

## Setup and Installation

**1. Clone the repository**

```bash
git clone https://github.com/YOUR_USERNAME/file-guardian.git
cd file-guardian
```

**2. Create and activate a virtual environment**

```bash
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**3. Install Python dependencies**

```bash
python -m pip install -r requirements.txt
```

**4. Configure `config.json`**

Set the monitored, organized and backup folder paths.

**5. Start the backend API**

```bash
python -m uvicorn api:app --reload
```

API documentation: http://127.0.0.1:8000/docs

**6. Start the file monitor**

```bash
python src/main.py
```

**7. Start the frontend**

```bash
cd frontend
npm install
npm run dev
```

Dashboard: http://localhost:5173

## Testing

Run the automated backend test suite:

```bash
python -m pytest
```

**Latest recorded result:** 88 tests passed.

## Future Enhancements

- Cloud backup integration.
- Desktop application packaging.
- File activity notifications.
- Downloadable integrity reports.
- Advanced recovery options.

## Author

**Rucha Sinkar**

B.E Computer Engineering

GitHub: https://github.com/RuchaSinkar

---

*File Guardian – Making file management organized, reliable and easier to monitor.*
