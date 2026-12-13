
import { useEffect, useState } from "react";
import { Files, Search, RefreshCw, RotateCcw } from "lucide-react";
import { getFiles, restoreFile } from "../services/api";

export default function FileManager() {
  const [files, setFiles] = useState([]);
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("");
  const [status, setStatus] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [restoringId, setRestoringId] = useState(null);

  async function loadFiles(showLoading = true) {
    if (showLoading) {
      setLoading(true);
      setError("");
    }

    try {
      const params = new URLSearchParams();

      if (search.trim()) params.set("search", search.trim());
      if (category) params.set("category", category);
      if (status) params.set("status", status);

      const query = params.toString();
      const data = await getFiles(query ? `?${query}` : "");

      setFiles(data);
      setError("");
    } catch (err) {
      setError("Could not load files. Check the API server.");
    } finally {
      if (showLoading) {
        setLoading(false);
      }
    }
  }

  async function handleRestore(file) {
    const confirmed = window.confirm(
      `Restore "${file.filename}" to its original location?`
    );

    if (!confirmed) return;

    setRestoringId(file.id);
    setMessage("");
    setError("");

    try {
      const result = await restoreFile(file.id);
      setMessage(result.message);
      await loadFiles();
    } catch (err) {
      setError(err.message || "Restoration failed.");
    } finally {
      setRestoringId(null);
    }
  }

  useEffect(() => {
    loadFiles(true);

    const intervalId = setInterval(() => {
      loadFiles(false);
    }, 10000);

    return () => {
      clearInterval(intervalId);
    };
  }, [search, category, status]);

  const getStatusClass = (status) => {
    const classes = {
      SUCCESS: "success",
      RESTORED: "restored",
      MODIFIED: "modified",
      DELETED: "deleted",
      FAILED: "failed"
    };

    return classes[status] || "";
  };

  const getStatusLabel = (status) => {
    const labels = {
      SUCCESS: "Organized",
      RESTORED: "Restored",
      MODIFIED: "Modified",
      DELETED: "Deleted",
      FAILED: "Failed"
    };

    return labels[status] || status;
  };

  const getActionLabel = (action) => {
    const labels = {
      MOVE: "File Organized",
      DUPLICATE: "Duplicate Detected",
      BACKUP: "Backup Created",
      RESTORE: "File Restored",
      BACKUP_RESTORED: "Backup Recovered"
    };

    return labels[action] || action || "—";
  };
  return (
    <div className="page">
      <div className="page-heading">
        <div>
          <h1>File Manager</h1>
          <p>View, search and filter your managed files.</p>
        </div>

        <button className="restore-button" onClick={loadFiles}>
          <RefreshCw size={16} /> Refresh
        </button>
      </div>

      {message && (
        <div className="success-message">
          {message}
        </div>
      )}

      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      <section className="panel">
        <div className="file-toolbar">
          <div className="search-box">
            <Search size={17} />
            <input
              type="text"
              placeholder="Search files by name..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>

          <select
            value={category}
            onChange={(e) => setCategory(e.target.value)}
          >
            <option value="">All Categories</option>
            <option value="Documents">Documents</option>
            <option value="Duplicates">Duplicates</option>
            <option value="Others">Others</option>
          </select>

          <select
            value={status}
            onChange={(e) => setStatus(e.target.value)}
          >
            <option value="">All Statuses</option>
            <option value="SUCCESS">Success</option>
            <option value="MODIFIED">Modified</option>
            <option value="DELETED">Deleted</option>
            <option value="RESTORED">Restored</option>
            <option value="FAILED">Failed</option>
          </select>
        </div>

        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>FILE NAME</th>
                <th>CATEGORY</th>
                <th>ACTION</th>
                <th>STATUS</th>
                <th>LOCATION</th>
                <th>OPERATIONS</th>
              </tr>
            </thead>

            <tbody>
              {loading ? (
                <tr>
                  <td colSpan="6">Loading files...</td>
                </tr>
              ) : error && files.length === 0 ? (
                <tr>
                  <td colSpan="6">{error}</td>
                </tr>
              ) : files.length === 0 ? (
                <tr>
                  <td colSpan="6">No matching files found.</td>
                </tr>
              ) : (
                files.map((file) => (
                  <tr key={file.id}>
                    <td className="file-name">
                      <Files size={16} />
                      {file.filename}
                    </td>

                    <td>{file.category}</td>
                      <td>{getActionLabel(file.action)}</td>

                      <td>
                        <span className={`status ${getStatusClass(file.status)}`}>
                          {getStatusLabel(file.status)}
                        </span>
                      </td>

                    <td className="file-location">
                      <span
                        className="path-text"
                        title={file.destination_path || "Original location"}
                      >
                        {file.destination_path || "—"}
                      </span>
                    </td>

                    <td>
                      {file.status === "SUCCESS" ? (
                        <button
                          className="refresh-button"
                          title="Move this file back to its original location"
                          onClick={() => handleRestore(file)}
                          disabled={restoringId !== null}
                        >
                          <RotateCcw size={14} />
                          {restoringId === file.id
                            ? "Restoring..."
                            : "Restore to Original"}
                        </button>
                      ) : file.status === "RESTORED" ? (
                        <span className="operation-complete">Already Restored</span>
                      ) : (
                        <span>—</span>
                      )}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>

        <div className="file-count">
          Showing {files.length} records
        </div>
      </section>
    </div>
  );
}
