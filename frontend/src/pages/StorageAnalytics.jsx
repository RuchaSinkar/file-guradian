
import { useEffect, useState } from "react";
import {
  HardDrive,
  Files,
  Database,
  TrendingUp,
  RefreshCw
} from "lucide-react";

import {
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid
} from "recharts";

import { getStorage } from "../services/api";

export default function StorageAnalytics() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadStorage(showLoading = true) {
    if (showLoading) {
      setLoading(true);
      setError("");
    }

    try {
      const result = await getStorage();
      setData(result);
      setError("");
    } catch (err) {
      setError("Could not load storage analytics. Check the API server.");
    } finally {
      if (showLoading) {
        setLoading(false);
      }
    }
  }

 useEffect(() => {
    loadStorage(true);

    const intervalId = setInterval(() => {
      loadStorage(false);
    }, 60000);

    return () => {
      clearInterval(intervalId);
    };
  }, []);


  function formatSize(bytes) {
    if (bytes === undefined || bytes === null) return "—";
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 ** 2) return `${(bytes / 1024).toFixed(1)} KB`;
    if (bytes < 1024 ** 3)
      return `${(bytes / 1024 ** 2).toFixed(2)} MB`;

    return `${(bytes / 1024 ** 3).toFixed(2)} GB`;
  }

  const categoryData = Object.entries(data?.category_sizes || {}).map(
    ([name, size]) => ({
      name,
      size: Number((size / (1024 * 1024)).toFixed(2)),
      percentage: data?.category_percentages?.[name] || 0
    })
  );

  const historyData = (data?.history || []).map((item) => ({
    date: item.date,
    size: Number((item.total_size / (1024 ** 3)).toFixed(3))
  }));

  const storageHealth = data?.health || "UNKNOWN";
  const growthPercentage = data?.growth?.growth_percentage;

  return (
    <div className="page">
      <div className="page-heading">
        <div>
          <h1>Storage Analytics</h1>
          <p>Understand storage usage, backup size and growth.</p>
        </div>

        <button className="refresh-button" onClick={loadStorage}>
          <RefreshCw size={16} /> Refresh
        </button>
      </div>

      {loading ? (
        <section className="panel">Loading storage analytics...</section>
      ) : error ? (
        <section className="panel">{error}</section>
      ) : (
        <>
          <div className="stats-grid">
            <div className="stat-card">
              <div className="stat-icon purple"><Database /></div>
              <p>Storage limit</p>
              <h2>{data.max_storage_mb} MB</h2>
              <p>{data.usage_percentage}% used</p>
            </div>

            <div className="stat-card">
              <div className="stat-icon green"><Files /></div>
              <p>Backup files</p>
              <h2>{data.total_files}</h2>
            </div>

            <div className="stat-card">
              <div className="stat-icon purple"><HardDrive /></div>
              <p>Storage used</p>
              <h2>{data.current_size_mb?.toFixed(1)} MB</h2>
              <p>Out of {data.max_storage_mb} MB</p>
            </div>

            <div className="stat-card">
              <div className="stat-icon orange"><TrendingUp /></div>
              <p>Storage growth</p>
              <h2>
                {growthPercentage === undefined
                  ? "N/A"
                  : `${growthPercentage > 0 ? "+" : ""}${growthPercentage.toFixed(1)}%`}
              </h2><p>{data.growth?.message || "No growth data available"}</p>
            </div>
          </div>
          <div className="storage-sections">
          <section className="panel storage-health-panel">
            <div className="panel-heading">
              <div>
                <h3>Storage Health</h3>
                <p>{data.recommendation || "Storage status overview"}</p>
              </div>

              <span className={`status ${
                storageHealth === "HEALTHY"
                  ? "success"
                  : storageHealth === "WARNING"
                  ? "warning"
                  : "deleted"
              }`}>
                {storageHealth}
              </span>
            </div>
          </section>

          <section className="panel">
            <div className="panel-heading">
              <div>
                <h3>Storage Capacity</h3>
                <p>
                  {data.current_size_mb} MB used of {data.max_storage_mb} MB
                </p>
              </div>
              <strong>{data.usage_percentage}%</strong>
            </div>

            <div className="storage-progress">
              <div
                className={`storage-progress-fill ${
                  storageHealth === "CRITICAL"
                    ? "critical"
                    : storageHealth === "WARNING"
                    ? "warning"
                    : "healthy"
                }`}
                style={{
                  width: `${Math.min(Math.max(data.usage_percentage || 0, 0), 100)}%`
                }}
              />
            </div>

            <div className="storage-progress-labels">
              <span>{data.current_size_mb?.toFixed(1)} MB used</span>
              <span>{data.max_storage_mb} MB total</span>
            </div>
          </section>

          <div className="overview-grid">
            <section className="panel">
              <div className="panel-heading">
                <div>
                  <h3>Storage by Category</h3>
                  <p>Backup storage used in MB</p>
                </div>
              </div>

              <div className="chart">
                {categoryData.length === 0 ? (
                  <p>No category storage data available.</p>
                ) : (
                  <ResponsiveContainer width="100%" height={280}>
                    <BarChart data={categoryData} layout="vertical" margin={{ top: 10, right: 20, left: 10, bottom: 10 }}>
                      <CartesianGrid
                        stroke="#252d38"
                        horizontal={false}
                      />
                      <XAxis
                        type="number"
                        stroke="#8fa3ba"
                        tick={{ fontSize: 12 }}
                      />
                      <YAxis
                        type="category"
                        dataKey="name"
                        stroke="#8fa3ba"
                        tick={{ fontSize: 12 }}
                        width={70}
                      />
                      <Tooltip
                        formatter={(value, name, props) => [
                          `${value} MB (${props.payload.percentage}%)`,
                          "Storage used"
                        ]}
                      />
                      <Bar
                        dataKey="size"
                        name="Storage (MB)"
                        fill="#42c99a"
                        radius={[0, 5, 5, 0]}
                        barSize={20}
                      />
                    </BarChart>
                  </ResponsiveContainer>
                )}
              </div>
              <div className="category-breakdown">
                {categoryData.map((category) => (
                  <div className="category-breakdown-item" key={category.name}>
                    <div className="category-breakdown-heading">
                      <span>{category.name}</span>
                      <strong>{category.percentage}%</strong>
                    </div>

                    <div className="category-mini-progress">
                      <div
                        style={{ width: `${Math.min(category.percentage, 100)}%` }}
                      />
                    </div>

                    <small>{category.size} MB</small>
                  </div>
                ))}
              </div>
            </section>

            <section className="panel">
              <div className="panel-heading">
                <div>
                  <h3>Storage Growth</h3>
                  <p>Recorded storage usage in GB</p>
                </div>
              </div>

              <div className="chart">
                {historyData.length === 0 ? (
                  <p>
                    No historical snapshots available yet.
                    Storage history will appear after snapshots are recorded.
                  </p>
                ) : (
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart
                      data={historyData}
                      margin={{ top: 10, right: 20, left: 5, bottom: 5 }}
                    >
                      <CartesianGrid
                        stroke="#252d38"
                        vertical={false}
                      />

                      <XAxis
                        dataKey="date"
                        stroke="#758091"
                        tickLine={false}
                        axisLine={false}
                        tick={{fontSize:12}}
                      />

                      <YAxis
                        stroke="#758091"
                        tickLine={false}
                        axisLine={false}
                        tickFormatter={(value) => `${value} GB`}
                        tick={{ fontSize: 12 }}
                        width={20}
                      />

                      <Tooltip
                        formatter={(value) => [`${value} GB`, "Storage used"]}
                        contentStyle={{
                          background: "#171e28",
                          border: "1px solid #303a47",
                          borderRadius: 10
                        }}
                      />

                      <Line
                        type="monotone"
                        dataKey="size"
                        name="Storage"
                        stroke="#718cf5"
                        strokeWidth={3}
                        dot={{ r: 4, fill: "#718cf5" }}
                        activeDot={{ r: 7 }}
                      />
                    </LineChart>
                  </ResponsiveContainer>
                )}
              </div>
            </section>
          </div>
          </div>
          <section className="panel">
            <div className="panel-heading">
              <div>
                <h3>Largest Backup Files</h3>
                <p>Top five files by backup size</p>
              </div>
            </div>

            <div className="table-wrap">
              <table className="largest-files-table">
                <thead>
                  <tr>
                    <th>FILE</th>
                    <th>SIZE</th>
                  </tr>
                </thead>
                <tbody>
                  {(data.largest_files || []).map((file, index) => (
                    <tr key={index}>
                      <td className="file-name">
                        <Database size={16} />
                        <span>{file.filename || file.name || file.path}</span>
                      </td>
                      <td>
                        <div className="file-size-cell">
                          <span>{formatSize(file.size)}</span>

                          <div className="file-size-bar">
                            <div
                              style={{
                                width: `${
                                  Math.min(
                                    (file.size / data.largest_files[0].size) * 100,
                                    100
                                  )
                                }%`
                              }}
                            />
                          </div>
                        </div>
                      </td>
                    </tr>
                  ))}

                  {(!data.largest_files ||
                    data.largest_files.length === 0) && (
                    <tr>
                      <td colSpan="2">No backup files available.</td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </section>
        </>
      )}
    </div>
  );
}
