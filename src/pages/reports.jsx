
import { useState } from "react";
import {
  BarChart3,
  TrendingUp,
  Droplet,
  Users,
  Download,
  CalendarDays,
  AlertTriangle,
} from "lucide-react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Legend,
} from "recharts";

const monthlyData = [
  { month: "Jan", donations: 85, requests: 70 },
  { month: "Feb", donations: 95, requests: 80 },
  { month: "Mar", donations: 110, requests: 95 },
  { month: "Apr", donations: 90, requests: 105 },
  { month: "May", donations: 125, requests: 100 },
  { month: "Jun", donations: 140, requests: 115 },
];

const inventoryData = [
  { name: "A+", value: 30 },
  { name: "A-", value: 10 },
  { name: "B+", value: 25 },
  { name: "B-", value: 8 },
  { name: "AB+", value: 12 },
  { name: "AB-", value: 5 },
  { name: "O+", value: 35 },
  { name: "O-", value: 15 },
];

const COLORS = [
  "#c52d48",
  "#e8a0ad",
  "#a51f3b",
  "#f3bdc7",
  "#d85b72",
  "#f5dce1",
  "#963047",
  "#ed879a",
];

function Reports() {
  const [startDate, setStartDate] = useState("2026-12-13");
  const [endDate, setEndDate] = useState("2027-06-13");

  const formatDate = (date) => {
    if (!date) return "Not selected";

    return new Date(date + "T00:00:00").toLocaleDateString("en-GB", {
      day: "2-digit",
      month: "short",
      year: "numeric",
    });
  };

  return (
    <div className="page-container">
      {/* Page Heading */}
      <div className="page-heading">
        <div>
          <h1>Reports & Analytics</h1>
          <p>
            Monitor blood bank performance, donation activity, and inventory
            insights.
          </p>
        </div>

        <button
          className="primary-btn"
          onClick={() => window.print()}
        >
          <Download size={16} />
          Export Report
        </button>
      </div>

      {/* Date Filters */}
      <div className="reports-controls">
        <div>
          <label>Start Date</label>
          <input
            type="date"
            value={startDate}
            max={endDate}
            onChange={(e) => setStartDate(e.target.value)}
          />
        </div>

        <div>
          <label>End Date</label>
          <input
            type="date"
            min={startDate}
            value={endDate}
            onChange={(e) => setEndDate(e.target.value)}
          />
        </div>
      </div>

      {/* Selected Date Range */}
      <div className="reports-info">
        <CalendarDays size={18} />
        <p>
          Report period: <strong>{formatDate(startDate)}</strong> to{" "}
          <strong>{formatDate(endDate)}</strong>
        </p>
      </div>

      {/* Summary Cards */}
      <div className="reports-stats">
        <div className="report-stat-card">
          <div className="report-stat-icon">
            <Users />
          </div>
          <div>
            <p>Total Registered Donors</p>
            <h2>1,250</h2>
            <span className="report-positive">Registered records</span>
          </div>
        </div>

        <div className="report-stat-card">
          <div className="report-stat-icon">
            <Droplet />
          </div>
          <div>
            <p>Total Donations</p>
            <h2>645</h2>
            <span className="report-positive">Donation records</span>
          </div>
        </div>

        <div className="report-stat-card">
          <div className="report-stat-icon">
            <BarChart3 />
          </div>
          <div>
            <p>Blood Requests</p>
            <h2>520</h2>
            <span className="report-positive">Request records</span>
          </div>
        </div>

        <div className="report-stat-card">
          <div className="report-stat-icon report-warning-icon">
            <AlertTriangle />
          </div>
          <div>
            <p>Expiry Alerts</p>
            <h2>12</h2>
            <span className="report-warning">Require attention</span>
          </div>
        </div>
      </div>

      {/* Charts */}
      <div className="reports-chart-grid">
        <div className="reports-chart-card">
          <div className="report-card-heading">
            <div>
              <h3>Donations vs Blood Requests</h3>
              <p>Monthly donation and request activity</p>
            </div>
            <TrendingUp size={20} />
          </div>

          <div className="report-chart-wrapper">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={monthlyData}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="month" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Bar
                  dataKey="donations"
                  name="Donations"
                  fill="#c52d48"
                  radius={[5, 5, 0, 0]}
                />
                <Bar
                  dataKey="requests"
                  name="Blood Requests"
                  fill="#e8a0ad"
                  radius={[5, 5, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="reports-chart-card">
          <div className="report-card-heading">
            <div>
              <h3>Blood Group Distribution</h3>
              <p>Current inventory distribution</p>
            </div>
            <Droplet size={20} />
          </div>

          <div className="report-chart-wrapper">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={inventoryData}
                  dataKey="value"
                  nameKey="name"
                  cx="50%"
                  cy="50%"
                  outerRadius={90}
                  innerRadius={48}
                  paddingAngle={3}
                  label
                >
                  {inventoryData.map((entry, index) => (
                    <Cell
                      key={entry.name}
                      fill={COLORS[index % COLORS.length]}
                    />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Blood Group Summary */}
      <div className="reports-table-card">
        <div className="report-card-heading">
          <div>
            <h3>Inventory Summary</h3>
            <p>Available units by blood group</p>
          </div>
        </div>

        <div className="table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>Blood Group</th>
                <th>Available Units</th>
                <th>Inventory Status</th>
              </tr>
            </thead>

            <tbody>
              {inventoryData.map((item) => (
                <tr key={item.name}>
                  <td>{item.name}</td>
                  <td>{item.value}</td>
                  <td>
                    <span
                      className={`status-badge ${
                        item.value < 10
                          ? "status-warning"
                          : "status-success"
                      }`}
                    >
                      {item.value < 10 ? "Low Stock" : "Available"}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Disclaimer */}
      <div className="reports-disclaimer">
        <AlertTriangle size={18} />
        <p>
          All figures shown are sample demonstration data. Actual reports
          will be generated from the connected blood bank database.
        </p>
      </div>
    </div>
  );
}

export default Reports;
