
import { useEffect, useState } from "react";
import { Search, Files, RefreshCw } from "lucide-react";
import { getHistory } from "../services/api";

export default function ActivityHistory() {
  const [records, setRecords] = useState([]);
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("All");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadHistory(showLoading = true) {
    if (showLoading) {
      setLoading(true);
      setError("");
    }

    try {
      const data = await getHistory();
      setRecords(data);
      setError("");
    } catch (err) {
      setError("Could not load activity history. Check the API server.");
    } finally {
      if (showLoading) {
        setLoading(false);
      }
    }
  }

  useEffect(() => {
    loadHistory(true);

    const intervalId = setInterval(() => {
      loadHistory(false);
    }, 10000);

    return () => {
      clearInterval(intervalId);
    };
  }, []);

  const filtered = records.filter((record) => {
    const matchesSearch = record.filename
      .toLowerCase()
      .includes(search.toLowerCase());

    const matchesStatus =
      status === "All" || record.status === status;

    return matchesSearch && matchesStatus;
  });

  const successful = records.filter(r => r.status === "SUCCESS").length;
  const restored = records.filter(r => r.status === "RESTORED").length;
  const warnings = records.filter(r =>
    ["MODIFIED", "DELETED", "FAILED"].includes(r.status)
  ).length;

  function formatTime(value) {
    if (!value) return "—";

    return new Date(value.replace(" ", "T") + "Z")
      .toLocaleString("en-IN", {
        day: "2-digit",
        month: "short",
        year: "numeric",
        hour: "2-digit",
        minute: "2-digit"
      });
  }

  function getRelativeTime(value) {
    if (!value) return "—";

    const date = new Date(value.replace(" ", "T") + "Z");
    if (Number.isNaN(date.getTime())) return "—";

    const seconds = Math.floor((Date.now() - date.getTime()) / 1000);

    if (seconds < 60) return "Just now";
    if (seconds < 3600) return `${Math.floor(seconds / 60)} minutes ago`;
    if (seconds < 86400) return `${Math.floor(seconds / 3600)} hours ago`;
    if (seconds < 604800) return `${Math.floor(seconds / 86400)} days ago`;

    return formatTime(value);
  }

  function getActionLabel(action) {
  const labels = {
    MOVE: "File Organized",
    DUPLICATE: "Duplicate Detected",
    BACKUP: "Backup Created",
    RESTORE: "File Restored",
    BACKUP_RESTORED: "Backup Recovered"
  };

  return labels[action] || action || "—";
}

  function getStatusLabel(value) {
    const labels = {
      SUCCESS: "Successful",
      RESTORED: "Restored",
      MODIFIED: "Modified",
      DELETED: "Deleted",
      FAILED: "Failed"
    };

    return labels[value] || value || "—";
  }

  function getStatusClass(value) {
    const classes = {
      SUCCESS: "success",
      RESTORED: "restored",
      MODIFIED: "modified",
      DELETED: "deleted",
      FAILED: "failed"
    };

    return classes[value] || "";
  }
  return (
    <div className="page">
      <div className="page-heading">
        <div>
          <h1>Activity History</h1>
          <p>Track every operation performed by File Guardian.</p>
        </div>

        <button className="refresh-button" onClick={loadHistory}>
          <RefreshCw size={16} /> Refresh
        </button>
      </div>

      <div className="stats-grid compact-stats">
        <div className="mini-stat">
          <span>Total operations</span>
          <strong>{records.length}</strong>
        </div>
        <div className="mini-stat">
          <span>Successful</span>
          <strong>{successful}</strong>
        </div>
        <div className="mini-stat">
          <span>Restored</span>
          <strong>{restored}</strong>
        </div>
        <div className="mini-stat">
          <span>Warnings</span>
          <strong>{warnings}</strong>
        </div>
      </div>

      <section className="panel">
        <div className="file-toolbar">
          <div className="search-box">
            <Search size={17} />
            <input
              placeholder="Search activity..."
              value={search}
              onChange={e => setSearch(e.target.value)}
            />
          </div>

          <select
            value={status}
            onChange={e => setStatus(e.target.value)}
          >
            <option value="All">All statuses</option>
            <option value="SUCCESS">SUCCESS</option>
            <option value="MODIFIED">MODIFIED</option>
            <option value="DELETED">DELETED</option>
            <option value="RESTORED">RESTORED</option>
            <option value="FAILED">FAILED</option>
          </select>
        </div>

        <div className="table-wrap">
          <table className="history-table">
            <thead>
              <tr>
                <th>FILE</th>
                <th>OPERATION</th>
                <th>DATE & TIME</th>
                <th>STATUS</th>
              </tr>
            </thead>

            <tbody>
              {loading ? (
                <tr><td colSpan="4">Loading activity...</td></tr>
              ) : error ? (
                <tr><td colSpan="4">{error}</td></tr>
              ) : filtered.length === 0 ? (
                <tr>
                  <td colSpan="4" className="empty-cell">
                    No activity found.
                  </td>
                </tr>
              ) : (
                filtered.map(record => (
                  <tr key={record.id}>
                    <td>
                      <div className="file-name">
                        <Files size={16} />
                        <span>{record.filename}</span>
                      </div>
                    </td>
                    <td>
                      <span className={`action-label ${
                        record.action === "BACKUP_RESTORED" ? "backup-recovery" : ""
                      }`}>
                        {getActionLabel(record.action)}
                      </span>
                    </td>
                    <td>
                      <div className="timestamp-cell">
                        <span>{formatTime(record.created_at)}</span>
                        <small>{getRelativeTime(record.created_at)}</small>
                      </div>
                    </td>
                    <td>
                      <span className={`status ${getStatusClass(record.status)}`}>
                        {getStatusLabel(record.status)}
                      </span>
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
