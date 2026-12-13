
import { Outlet, useLocation } from "react-router-dom";
import { Search, Bell } from "lucide-react";
import Sidebar from "../components/Sidebar";

const pageNames = {
  "/": "Overview",
  "/files": "File Manager",
  "/history": "Activity History",
  "/integrity": "Integrity Monitor",
  "/backups": "Backup Manager",
  "/storage": "Storage Analytics"
};

export default function DashboardLayout() {
  const location = useLocation();
  const pageName = pageNames[location.pathname] || "File Guardian";

  return (
    <div className="app-shell">
      <Sidebar />

      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumb">
            Workspace <span>/</span> <b>{pageName}</b>
          </div>

          <div className="top-actions">
            <div className="monitor-pill">
              <i className="green-dot"/> Monitoring active
            </div>
            <button className="icon-button"><Search size={18}/></button>
            <button className="icon-button"><Bell size={18}/></button>
            <div className="top-avatar">R</div>
          </div>
        </header>

        <div className="content">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
