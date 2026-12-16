
import { useState } from "react";
import {
  CalendarDays,
  TrendingUp,
  Droplet,
  AlertTriangle,
  BarChart3,
} from "lucide-react";
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";

// Sample demonstration data
const demandData = [
  { month: "Jan", actual: 120, predicted: 130 },
  { month: "Feb", actual: 135, predicted: 140 },
  { month: "Mar", actual: 150, predicted: 145 },
  { month: "Apr", actual: 140, predicted: 155 },
  { month: "May", actual: 165, predicted: 170 },
  { month: "Jun", actual: 180, predicted: 175 },
  { month: "Jul", actual: 170, predicted: 185 },
  { month: "Aug", actual: 190, predicted: 195 },
  { month: "Sep", actual: 200, predicted: 205 },
  { month: "Oct", actual: 185, predicted: 195 },
  { month: "Nov", actual: 210, predicted: 215 },
  { month: "Dec", actual: 220, predicted: 225 },
];

const groupData = [
  { group: "A+", demand: 85 },
  { group: "A-", demand: 35 },
  { group: "B+", demand: 75 },
  { group: "B-", demand: 25 },
  { group: "AB+", demand: 40 },
  { group: "AB-", demand: 15 },
  { group: "O+", demand: 110 },
  { group: "O-", demand: 45 },
];

function Forecasting() {
  const [startDate, setStartDate] = useState("2026-12-13");
  const [endDate, setEndDate] = useState("2027-06-13");
  const [selectedGroup, setSelectedGroup] = useState("All Groups");

  const filteredGroupData =
    selectedGroup === "All Groups"
      ? groupData
      : groupData.filter((item) => item.group === selectedGroup);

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
          <h1>Demand Forecasting</h1>
          <p>
            Analyze blood demand trends and view predicted future requirements.
          </p>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="forecast-stats">
        <div className="forecast-stat-card">
          <div className="forecast-icon">
            <CalendarDays />
          </div>
          <div>
            <p>Selected Forecast Range</p>
            <h2>Custom Range</h2>
          </div>
        </div>

        <div className="forecast-stat-card">
          <div className="forecast-icon">
            <TrendingUp />
          </div>
          <div>
            <p>Predicted Demand</p>
            <h2>225 Units</h2>
          </div>
        </div>

        <div className="forecast-stat-card">
          <div className="forecast-icon warning-forecast-icon">
            <AlertTriangle />
          </div>
          <div>
            <p>Potential Shortage</p>
            <h2>3 Blood Groups</h2>
          </div>
        </div>

        <div className="forecast-stat-card">
          <div className="forecast-icon">
            <Droplet />
          </div>
          <div>
            <p>Highest Demand</p>
            <h2>O+ Positive</h2>
          </div>
        </div>
      </div>

      {/* Forecast Filters */}
      <div className="forecast-controls">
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

        <div>
          <label>Blood Group</label>
          <select
            value={selectedGroup}
            onChange={(e) => setSelectedGroup(e.target.value)}
          >
            <option value="All Groups">All Groups</option>
            {groupData.map((item) => (
              <option key={item.group} value={item.group}>
                {item.group}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Selected Range Display */}
      <div className="forecast-info">
        <CalendarDays size={18} />
        <p>
          Forecast range: <strong>{formatDate(startDate)}</strong> to{" "}
          <strong>{formatDate(endDate)}</strong>
        </p>
      </div>

      {/* Charts */}
      <div className="forecast-chart-grid">
        <div className="forecast-chart-card">
          <div className="forecast-card-heading">
            <div>
              <h3>Blood Demand Trends</h3>
              <p>Actual demand compared with predicted demand</p>
            </div>
            <BarChart3 size={20} />
          </div>

          <div className="chart-wrapper">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={demandData}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="month" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Line
                  type="monotone"
                  dataKey="actual"
                  name="Actual Demand"
                  stroke="#c52d48"
                  strokeWidth={3}
                  dot={{ r: 4 }}
                />
                <Line
                  type="monotone"
                  dataKey="predicted"
                  name="Predicted Demand"
                  stroke="#e8a0ad"
                  strokeWidth={3}
                  strokeDasharray="6 4"
                  dot={{ r: 4 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="forecast-chart-card">
          <div className="forecast-card-heading">
            <div>
              <h3>Demand by Blood Group</h3>
              <p>Estimated units required by blood group</p>
            </div>
            <Droplet size={20} />
          </div>

          <div className="chart-wrapper">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={filteredGroupData}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="group" />
                <YAxis />
                <Tooltip />
                <Bar
                  dataKey="demand"
                  name="Required Units"
                  fill="#c52d48"
                  radius={[6, 6, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Forecast Summary Table */}
      <div className="forecast-table-card">
        <div className="forecast-card-heading">
          <div>
            <h3>Blood Group Forecast Summary</h3>
            <p>Estimated demand for each blood group</p>
          </div>
        </div>

        <div className="table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>Blood Group</th>
                <th>Predicted Demand</th>
                <th>Demand Status</th>
              </tr>
            </thead>

            <tbody>
              {filteredGroupData.map((item) => (
                <tr key={item.group}>
                  <td>{item.group}</td>
                  <td>{item.demand} Units</td>
                  <td>
                    <span
                      className={`status-badge ${
                        item.demand >= 80
                          ? "status-warning"
                          : "status-success"
                      }`}
                    >
                      {item.demand >= 80 ? "High Demand" : "Normal"}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Disclaimer */}
      <div className="forecast-disclaimer">
        <AlertTriangle size={18} />
        <p>
          These figures are sample demonstration data. Actual demand
          predictions will be generated by the trained forecasting model
          after backend and dataset integration. Forecasts support staff
          planning and do not replace professional decisions.
        </p>
      </div>
    </div>
  );
}

export default Forecasting;
