
import { useEffect, useState } from "react";
import {
  Files, HardDrive, ShieldCheck, Database,
  ArrowUpRight, Activity
} from "lucide-react";

import {
  AreaChart, Area, XAxis, YAxis, Tooltip,
  ResponsiveContainer, CartesianGrid
} from "recharts";

import {
  getOverview,
  getBackups,
  getStorage,
  getHistory
} from "../services/api";


function StatCard({ icon: Icon, label, value, color }) {
  return (
    <div className="stat-card">
      <div className="stat-top">
        <div className={`stat-icon ${color}`}>
          <Icon size={20} />
        </div>
        <span className="stat-change">
          <ArrowUpRight size={14} /> Live
        </span>
      </div>
      <p>{label}</p>
      <h2>{value}</h2>
    </div>
  );
}

export default function Overview() {
  const [activityHistory, setActivityHistory] = useState([]);
  const [overview, setOverview] = useState(null);
  const [backups, setBackups] = useState(null);
  const [storage, setStorage] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  
  useEffect(() => {
    let isMounted = true;

    async function loadDashboard() {
      try {
        const [
          overviewData,
          backupData,
          storageData,
          historyData
        ] = await Promise.all([
          getOverview(),
          getBackups(),
          getStorage(),
          getHistory()
        ]);

        if (isMounted) {
          setOverview(overviewData);
          setBackups(backupData);
          setStorage(storageData);
          setActivityHistory(historyData);
          setError("");
        }
      } catch (err) {
        if (isMounted) {
          setError("Unable to load dashboard data. Check the API server.");
          console.error(err);
        }
      } finally {
        if (isMounted) {
          setLoading(false);
        }
      }
    }

    loadDashboard();

    const intervalId = setInterval(loadDashboard, 10000);

    return () => {
      isMounted = false;
      clearInterval(intervalId);
    };
  }, []);


  if (loading) {
    return <div className="page"><h2>Loading dashboard...</h2></div>;
  }

  if (error) {
    return <div className="page"><h2>{error}</h2></div>;
  }

  const recentActivities = overview.recent_activity || [];
  const chartData = (() => {
    const days = [];

    for (let i = 6; i >= 0; i--) {
      const date = new Date();
      date.setDate(date.getDate() - i);

      const key = [
        date.getFullYear(),
        String(date.getMonth() + 1).padStart(2, "0"),
        String(date.getDate()).padStart(2, "0")
      ].join("-");

      days.push({
        key,
        day: date.toLocaleDateString("en-IN", {
          weekday: "short"
        }),
        files: 0
      });
    }

    activityHistory.forEach((record) => {
      if (!record.created_at) return;

      const date = new Date(
        record.created_at.replace(" ", "T") + "Z"
      );

      if (Number.isNaN(date.getTime())) return;

      const key = [
        date.getFullYear(),
        String(date.getMonth() + 1).padStart(2, "0"),
        String(date.getDate()).padStart(2, "0")
      ].join("-");

      const matchingDay = days.find((day) => day.key === key);

      if (matchingDay) {
        matchingDay.files++;
      }
    });

    return days;
  })();
  const formatStorage = (bytes) => {
    if (!bytes) return "0 MB";
    return bytes >= 1024 * 1024 * 1024
      ? `${(bytes / (1024 * 1024 * 1024)).toFixed(2)} GB`
      : `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
  };

  const formatTime = (value) => {
    if (!value) return "—";

    const date = new Date(value.replace(" ", "T") + "Z");

    if (Number.isNaN(date.getTime())) return value;

    return date.toLocaleString();
  };

  const getStatusClass = (status) => {
    if (status === "SUCCESS" || status === "RESTORED") return "success";
    if (status === "FAILED" || status === "MODIFIED" || status === "DELETED") return "warning";
    return "";
  };

  return (
    <div className="page">
      <div className="page-heading">
        <div>
          <h1>Overview</h1>
          <p>Here's what's happening with your files.</p>
        </div>
        <span className="live-label"><i /> SYSTEM MONITORING</span>
      </div>

      <div className="stats-grid">
        <StatCard
          icon={Files}
          label="Files Managed"
          value={overview.total_files}
          color="blue"
        />
        <StatCard
          icon={HardDrive}
          label="Storage Used"
          value={formatStorage(storage.total_size)}
          color="purple"
        />
        <StatCard
          icon={ShieldCheck}
          label="Files Protected"
          value={overview.successful}
          color="green"
        />
        <StatCard
          icon={Database}
          label="Total Backups"
          value={backups.total_backups}
          color="orange"
        />
      </div>

      <div className="overview-grid">
        <section className="panel chart-panel">
          <div className="panel-heading">
            <div>
              <h3>File Activity</h3>
              <p>File operations recorded over the last 7 days</p>
            </div>
            <span className="panel-tag">LIVE DATABASE</span>
          </div>

          <div className="chart">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={chartData}>
                <defs>
                  <linearGradient id="activityFill" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#42c99a" stopOpacity={0.28}/>
                    <stop offset="95%" stopColor="#42c99a" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid stroke="#252d38" vertical={false}/>
                <XAxis dataKey="day" stroke="#758091" tickLine={false} axisLine={false}/>
                <YAxis stroke="#758091" tickLine={false} axisLine={false}/>
                <Tooltip contentStyle={{background:"#171e28", border:"1px solid #303a47", borderRadius:10}}/>
                <Area type="monotone" dataKey="files" stroke="#42c99a" strokeWidth={2.5} fill="url(#activityFill)"/>
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="panel health-panel">
          <div className="panel-heading">
            <div>
              <h3>System Health</h3>
              <p>Current protection status</p>
            </div>
            <Activity size={19} color="#42c99a"/>
          </div>

          <div className="health-score">
            <div className="health-ring">
              <strong>{storage.health === "HEALTHY" ? "OK" : storage.health}</strong>
              <small>{storage.health}</small>
            </div>
          </div>

          <div className="health-row">
            <span><i className="dot green-dot"/> API connection</span>
            <b>Active</b>
          </div>

          <div className="health-row">
            <span><i className="dot green-dot"/> Backup storage</span>
            <b>{storage.health}</b>
          </div>

          <div className="health-row">
            <span><i className="dot green-dot"/> Backup files</span>
            <b>{backups.intact_files} intact</b>
          </div>
        </section>
      </div>

      <section className="panel activity-panel">
        <div className="panel-heading">
          <div>
            <h3>Recent Activity</h3>
            <p>Your latest file operations</p>
          </div>
          <span className="panel-tag">LIVE DATABASE</span>
        </div>

        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>FILE NAME</th>
                <th>ACTION</th>
                <th>TIME</th>
                <th>STATUS</th>
              </tr>
            </thead>

            <tbody>
              {recentActivities.length > 0 ? (
                recentActivities.map((item) => (
                  <tr key={item.id}>
                    <td className="file-name">
                      <Files size={16}/>{item.filename}
                    </td>
                    <td>{item.action}</td>
                    <td>{formatTime(item.created_at)}</td>
                    <td>
                      <span className={`status ${getStatusClass(item.status)}`}>
                        {item.status}
                      </span>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="4">No file activity recorded yet.</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
