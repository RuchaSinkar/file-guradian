
import {
  ShieldCheck, LayoutDashboard, Files, History,
  Database, HardDrive, Settings, FolderOpen
} from "lucide-react";

import { NavLink } from "react-router-dom";

const navItems = [
  { label: "Overview", path: "/", icon: LayoutDashboard },
  { label: "File Manager", path: "/files", icon: Files },
  { label: "Activity History", path: "/history", icon: History },
  { label: "Integrity Monitor", path: "/integrity", icon: ShieldCheck },
  { label: "Backup Manager", path: "/backups", icon: Database },
  { label: "Storage Analytics", path: "/storage", icon: HardDrive }
];

export default function Sidebar() {
  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-logo"><ShieldCheck size={23}/></div>
        <div>
          <h2>file<span>guardian</span></h2>
          <small>PERSONAL FILE SECURITY</small>
        </div>
      </div>

      <div className="workspace">
        <FolderOpen size={18}/>
        <div><small>WORKSPACE</small><strong>My System</strong></div>
      </div>

      <p className="nav-heading">MENU</p>

      <nav>
        {navItems.map(({ label, path, icon: Icon }) => (
          <NavLink
            to={path}
            key={path}
            end={path === "/"}
            className={({ isActive }) =>
              `nav-link ${isActive ? "active" : ""}`
            }
          >
            <Icon size={19}/>
            <span>{label}</span>
          </NavLink>
        ))}
      </nav>

      <div className="sidebar-bottom">
        <div className="monitor-card">
          <span className="green-dot"/>
          <div>
            <strong>Guardian active</strong>
            <small>Monitoring enabled</small>
          </div>
        </div>
        <div className="nav-link">
          <Settings size={19}/><span>Settings</span>
        </div>
      </div>
    </aside>
  );
}
