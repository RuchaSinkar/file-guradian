
import { useEffect, useState } from "react";
import {
  ShieldCheck,
  AlertTriangle,
  Trash2,
  CheckCircle2,
  RefreshCw
} from "lucide-react";
import { getIntegrity } from "../services/api";

export default function IntegrityMonitor() {
  const [data, setData] = useState({
    summary: { total: 0, intact: 0, modified: 0, deleted: 0 },
    files: []
  });

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [lastUpdated, setLastUpdated] = useState(null);

  async function loadIntegrity(showLoading = true) {
    if (showLoading) {
      setLoading(true);
      setError("");
    }

    try {
      const result = await getIntegrity();
      setData(result);
      setLastUpdated(new Date());
      setError("");
    } catch (err) {
      setError("Could not load integrity data. Check the API server.");
    } finally {
      if (showLoading) {
        setLoading(false);
      }
    }
  }

  useEffect(() => {
    loadIntegrity(true);

    const intervalId = setInterval(() => {
      loadIntegrity(false);
    }, 10000);

    return () => {
      clearInterval(intervalId);
    };
  }, []);

  function getStatus(status) {
    if (status === "SUCCESS") return "Healthy";
    if (status === "MODIFIED") return "Modified";
    if (status === "DELETED") return "Deleted";
    return status;
  }

  function getDetails(status) {
    const details = {
      SUCCESS: "No integrity issue recorded. File is marked healthy.",
      MODIFIED: "SHA-256 checksum indicates that the file was modified.",
      DELETED: "File no longer exists at its organized destination."
    };

    return details[status] || "Integrity status recorded in database.";
  }

  function formatLastUpdated() {
    if (!lastUpdated) return "Not available";

    return lastUpdated.toLocaleTimeString("en-IN", {
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit"
    });
  }

  return (
    <div className="page">
      <div className="page-heading">
        <div>
          <h1>Integrity Monitor</h1>
          <p>Monitor file integrity and detect unexpected changes.</p>
        </div>
          <button
            className="refresh-button"
            onClick={() => loadIntegrity(true)}
            disabled={loading}
          >
          <RefreshCw size={16} /> Refresh
        </button>
      </div>
      <section className="panel integrity-info">
        <div className="integrity-info-header">
          <ShieldCheck size={22} />
          <div>
            <h3>Integrity Monitoring Active</h3>
            <p>
              Backend integrity checks run every 30 seconds.
              Dashboard data refreshes every 10 seconds.
            </p>
          </div>
        </div>

        <div className="integrity-update">
          Last data refresh: <strong>{formatLastUpdated()}</strong>
        </div>
      </section>
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon green"><CheckCircle2 /></div>
          <p>Healthy files</p>
          <h2>{data.summary.intact}</h2>
        </div>

        <div className="stat-card">
          <div className="stat-icon orange"><AlertTriangle /></div>
          <p>Modified files</p>
          <h2>{data.summary.modified}</h2>
        </div>

        <div className="stat-card">
          <div className="stat-icon red"><Trash2 /></div>
          <p>Deleted files</p>
          <h2>{data.summary.deleted}</h2>
        </div>

        <div className="stat-card">
          <div className="stat-icon blue"><ShieldCheck /></div>
          <p>Tracked files</p>
          <h2>{data.summary.total}</h2>
        </div>
      </div>

      <section className="panel">
        <div className="panel-heading">
          <div>
            <h3>File Integrity Status</h3>
            <p>Integrity statuses recorded in the database</p>
          </div>
        </div>

        <div className="table-wrap">
          <table className="integrity-table">
            <thead>
              <tr>
                <th>FILE</th>
                <th>STATUS</th>
                <th>DETAILS</th>
              </tr>
            </thead>

            <tbody>
              {loading ? (
                <tr><td colSpan="3">Loading integrity records...</td></tr>
              ) : error ? (
                <tr><td colSpan="3">{error}</td></tr>
              ) : data.files.length === 0 ? (
                <tr><td colSpan="3">No integrity records found.</td></tr>
              ) : (
                data.files.map((item) => (
                  <tr key={item.id}>
                    <td className="file-name">
                      <ShieldCheck size={16} />
                      <span>{item.filename}</span>
                    </td>

                    <td>
                      <span className={`status integrity-${item.status.toLowerCase()}`}>
                        {getStatus(item.status)}
                      </span>
                    </td>

                    <td>{getDetails(item.status)}</td>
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
