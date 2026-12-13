import "./App.css";


import { Routes, Route } from "react-router-dom";

import DashboardLayout from "./layouts/DashboardLayout";

import Overview from "./pages/Overview";
import FileManager from "./pages/FileManager";
import ActivityHistory from "./pages/ActivityHistory";
import IntegrityMonitor from "./pages/IntegrityMonitor";
import BackupManager from "./pages/BackupManager";
import StorageAnalytics from "./pages/StorageAnalytics";

function App() {
  return (
    <Routes>
      <Route element={<DashboardLayout />}>
        <Route path="/" element={<Overview />} />
        <Route path="/files" element={<FileManager />} />
        <Route path="/history" element={<ActivityHistory />} />
        <Route path="/integrity" element={<IntegrityMonitor />} />
        <Route path="/backups" element={<BackupManager />} />
        <Route path="/storage" element={<StorageAnalytics />} />
      </Route>
    </Routes>
  );
}

export default App;

