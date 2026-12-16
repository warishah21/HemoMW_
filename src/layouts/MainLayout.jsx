
import { useState, useEffect } from "react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { apiRequest } from "../api";
import {
  LayoutDashboard,
  Users,
  Droplet,
  ClipboardList,
  Activity,
  BarChart3,
  Settings,
  LogOut,
  Sun,
  Moon,
  BrainCircuit,
  Bot
} from "lucide-react";

const menuItems = [
  { name: "Dashboard", path: "/dashboard", icon: LayoutDashboard },
  { name: "Donor Screening", path: "/donors", icon: Users },
  { name: "Blood Inventory", path: "/inventory", icon: Droplet },
  { name: "Emergency Requests", path: "/emergency", icon: ClipboardList },
  { name: "Demand Forecasting", path: "/forecasting", icon: Activity },
  { name: "Reports & Analytics", path: "/reports", icon: BarChart3 },
  { name: "AI Explainability", path: "/explainability", icon: BrainCircuit },
  { name: "AI Assistant", path: "/ai-assistant", icon: Bot },
];

export default function MainLayout() {
  const [darkMode, setDarkMode] = useState(
    () => localStorage.getItem("hemomw-theme") === "dark"
  );

  const navigate = useNavigate();
  const user = useAuth();
  const items = user?.role === "admin" ? [adminItem, ...menuItems] : menuItems;

  const handleLogout = async (e) => {
    e.preventDefault();
    try {
      await apiRequest("/auth/logout", { method: "POST" });
    } catch (err) {
      // 401 means the session already ended, so it is safe to leave
      if (err.status !== 401) {
        alert("Logout failed. Please check the server and try again.");
        return;
      }
    }
    navigate("/", { replace: true });
  };

  useEffect(() => {
    document.documentElement.classList.toggle("dark-mode", darkMode);
    localStorage.setItem("hemomw-theme", darkMode ? "dark" : "light");
  }, [darkMode]);

  const toggleTheme = () => {
    setDarkMode((previousMode) => !previousMode);
  };

  return (
    <div className="app-layout">

      <aside className="sidebar">

        <div className="sidebar-brand">
          <Droplet size={30} />
          <div>
            <h2>HemoMW</h2>
            <span>Blood Bank Intelligence</span>
          </div>
        </div>

        <p className="menu-heading">MAIN MENU</p>

        <nav className="sidebar-nav">
          {items.map((item) => {
            const Icon = item.icon;

            return (
              <NavLink
                key={item.path}
                to={item.path}
                className={({ isActive }) =>
                  isActive ? "nav-item active" : "nav-item"
                }
              >
                <Icon size={19} />
                <span>{item.name}</span>
              </NavLink>
            );
          })}
        </nav>

        <div className="sidebar-bottom">

          <NavLink to="/settings" className="nav-item">
            <Settings size={19} />
            <span>Settings</span>
          </NavLink>

          <NavLink to="/" className="nav-item" onClick={handleLogout}>
            <LogOut size={19} />
            <span>Logout</span>
          </NavLink>

        </div>

      </aside>

      <main className="main-content">

        <button
          className="theme-toggle"
          onClick={toggleTheme}
          type="button"
          aria-label={darkMode ? "Switch to light mode" : "Switch to dark mode"}
          title={darkMode ? "Switch to Light Mode" : "Switch to Dark Mode"}
        >
          {darkMode ? <Sun size={20} /> : <Moon size={20} />}
        </button>

        <Outlet />

      </main>

    </div>
  );
}
