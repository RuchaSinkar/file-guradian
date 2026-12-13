
import { useEffect, useState } from "react";
import {
  Database,
  Search,
  Archive,
  ShieldCheck,
  HardDrive,
  RefreshCw,
  RotateCcw,
  CheckCircle
} from "lucide-react";
import { getBackups, restoreBackup } from "../services/api";

export default function BackupManager() {
  const [data, setData] = useState({
    total_backups: 0,
    intact_files: 0,
    missing_files: 0,
    storage: {},
    backups: []
  });

  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [restoringId, setRestoringId] = useState(null);

  async function loadBackups(showLoading = true) {
    if (showLoading) {
      setLoading(true);
      setError("");
    }

    try {
      const result = await getBackups();
      setData(result);
      setError("");
    } catch (err) {
      setError("Could not load backups. Check the API server.");
    } finally {
      if (showLoading) {
        setLoading(false);
      }
    }
  }

  useEffect(() => {
    loadBackups(true);

    const intervalId = setInterval(() => {
      loadBackups(false);
    }, 10000);

    return () => {
      clearInterval(intervalId);
    };
  }, []);

  async function handleRestore(backup) {
    const confirmed = window.confirm(
      `Recover "${backup.filename}" from its backup?`
    );

    if (!confirmed) return;

    setRestoringId(backup.id);
    setMessage("");
    setError("");

    try {
      const result = await restoreBackup(backup.id);
      setMessage(result.message);
      await loadBackups();
    } catch (err) {
      setError(err.message || "Backup restoration failed.");
    } finally {
      setRestoringId(null);
    }
  }

  function formatSize(bytes) {
    if (bytes === undefined || bytes === null) return "—";
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    if (bytes < 1024 * 1024 * 1024)
      return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;

    return `${(bytes / (1024 * 1024 * 1024)).toFixed(2)} GB`;
  }

  function formatDate(value) {
    if (!value) return "—";

    return new Date(value.replace(" ", "T") + "Z")
      .toLocaleDateString("en-IN", {
        day: "2-digit",
        month: "short",
        year: "numeric"
      });
  }

  const filtered = data.backups.filter((backup) =>
    backup.filename.toLowerCase().includes(search.toLowerCase())
  );

  const storageSize = data.storage?.total_size || 0;

  return (
    <div className="page">
      <div className="page-heading">
        <div>
          <h1>Backup Manager</h1>
          <p>Review backup copies and their availability.</p>
        </div>

        <button className="refresh-button" onClick={loadBackups}>
          <RefreshCw size={16} /> Refresh
        </button>
      </div>

      {message && (
        <div className="success-message">{message}</div>
      )}

      {error && (
        <div className="error-message">{error}</div>
      )}

      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon blue"><Database /></div>
          <p>Total backups</p>
          <h2>{data.total_backups}</h2>
        </div>

        <div className="stat-card">
          <div className="stat-icon green"><ShieldCheck /></div>
          <p>Available backups</p>
          <h2>{data.intact_files}</h2>
        </div>

        <div className="stat-card">
          <div className="stat-icon orange"><Archive /></div>
          <p>Missing backups</p>
          <h2>{data.missing_files}</h2>
        </div>

        <div className="stat-card">
          <div className="stat-icon purple"><HardDrive /></div>
          <p>Backup storage</p>
          <h2>{formatSize(storageSize)}</h2>
        </div>
      </div>

      <section className="panel">
        <div className="file-toolbar">
          <div className="search-box">
            <Search size={17} />
            <input
              placeholder="Search backups..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
        </div>

        <div className="table-wrap">
          <table className="backup-table">
            <thead>
              <tr>
                <th>BACKUP FILE</th>
                <th>CATEGORY</th>
                <th>BACKUP LOCATION</th>
                <th>DATE</th>
                <th>AVAILABILITY</th>
                <th>OPERATIONS</th>
              </tr>
            </thead>

            <tbody>
              {loading ? (
                <tr><td colSpan="6">Loading backups...</td></tr>
              ) : error && data.backups.length === 0 ? (
                <tr><td colSpan="6">{error}</td></tr>
              ) : filtered.length === 0 ? (
                <tr>
                  <td colSpan="6" className="empty-cell">
                    No backups found.
                  </td>
                </tr>
              ) : (
                filtered.map((backup) => (
                  <tr key={backup.id}>
                    <td className="file-name">
                      <Database size={16} />
                      <span>{backup.filename}</span>
                    </td>

                    <td>{backup.category}</td>

                    <td
                      className="file-location"
                      title={backup.backup_path}
                    >
                      {backup.backup_path}
                    </td>

                    <td>{formatDate(backup.created_at)}</td>

                    <td>
                      <span className={`status ${
                        backup.backup_exists ? "success" : "warning"
                      }`}>
                        {backup.backup_exists ? "Available" : "Missing"}
                      </span>
                    </td>

                    <td>
                      {!backup.backup_exists ? (
                        <span className="missing-label">Backup Missing</span>
                      ) : backup.recovered ? (
                        <span className="recovered-label">
                          <CheckCircle size={14} />
                          Recovered
                        </span>
                      ) : (
                        <button
                          className="restore-button"
                          onClick={() => handleRestore(backup)}
                          disabled={restoringId !== null}
                        >
                          <RotateCcw size={14} />
                          Restore
                        </button>
                      )}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
