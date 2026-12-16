
import React, { useState } from "react";
import {
  Search,
  Plus,
  AlertTriangle,
  Clock,
  CheckCircle,
  Droplet,
  Filter,
  Eye,
} from "lucide-react";

const initialRequests = [
  {
    id: "ER001",
    hospital: "City General Hospital",
    bloodGroup: "O-",
    units: 4,
    urgency: "Critical",
    date: "13 Dec 2026",
    status: "Pending",
  },
  {
    id: "ER002",
    hospital: "National Medical Centre",
    bloodGroup: "A+",
    units: 3,
    urgency: "High",
    date: "13 Dec 2026",
    status: "In Progress",
  },
  {
    id: "ER003",
    hospital: "South City Hospital",
    bloodGroup: "B+",
    units: 2,
    urgency: "Normal",
    date: "12 Dec 2026",
    status: "Completed",
  },
  {
    id: "ER004",
    hospital: "Jinnah Medical Hospital",
    bloodGroup: "AB-",
    units: 2,
    urgency: "Critical",
    date: "12 Dec 2026",
    status: "Pending",
  },
];

function Emergency() {
  const [requests, setRequests] = useState(initialRequests);
  const [searchTerm, setSearchTerm] = useState("");
  const [filterUrgency, setFilterUrgency] = useState("All");

  const pending = requests.filter(
    (request) => request.status === "Pending"
  ).length;

  const critical = requests.filter(
    (request) => request.urgency === "Critical"
  ).length;

  const completed = requests.filter(
    (request) => request.status === "Completed"
  ).length;

  const filteredRequests = requests.filter((request) => {
    const matchesSearch =
      request.hospital.toLowerCase().includes(searchTerm.toLowerCase()) ||
      request.id.toLowerCase().includes(searchTerm.toLowerCase()) ||
      request.bloodGroup.toLowerCase().includes(searchTerm.toLowerCase());

    const matchesUrgency =
      filterUrgency === "All" || request.urgency === filterUrgency;

    return matchesSearch && matchesUrgency;
  });

  const updateStatus = (id, status) => {
    setRequests((previous) =>
      previous.map((request) =>
        request.id === id ? { ...request, status } : request
      )
    );
  };

  const addRequest = () => {
    const hospital = window.prompt("Enter hospital name:");
    if (!hospital?.trim()) return;

    const bloodGroup = window.prompt("Enter required blood group (e.g. O+):");
    if (!["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"].includes(bloodGroup)) {
      window.alert("Please enter a valid blood group.");
      return;
    }

    const units = Number(window.prompt("Enter required units:"));
    if (!Number.isInteger(units) || units <= 0) {
      window.alert("Please enter a positive whole number of units.");
      return;
    }

    setRequests((previous) => [
      {
        id: `ER${String(Date.now()).slice(-5)}`,
        hospital: hospital.trim(),
        bloodGroup,
        units,
        urgency: "Normal",
        date: new Date().toLocaleDateString("en-GB"),
        status: "Pending",
      },
      ...previous,
    ]);
  };

  return (
    <div className="dashboard-content emergency-page">
      <div className="page-heading">
        <div>
          <h1>Emergency Requests</h1>
          <p>Manage urgent blood requirements and monitor request progress.</p>
        </div>

        <button className="primary-btn" onClick={addRequest}>
          <Plus size={18} /> New Request
        </button>
      </div>

      <div className="emergency-stats">
        <div className="emergency-stat-card">
          <div className="emergency-stat-icon">
            <Droplet />
          </div>
          <div>
            <p>Total Requests</p>
            <h2>{requests.length}</h2>
          </div>
        </div>

        <div className="emergency-stat-card">
          <div className="emergency-stat-icon critical-stat-icon">
            <AlertTriangle />
          </div>
          <div>
            <p>Critical Requests</p>
            <h2>{critical}</h2>
          </div>
        </div>

        <div className="emergency-stat-card">
          <div className="emergency-stat-icon warning-stat-icon">
            <Clock />
          </div>
          <div>
            <p>Pending Requests</p>
            <h2>{pending}</h2>
          </div>
        </div>

        <div className="emergency-stat-card">
          <div className="emergency-stat-icon success-stat-icon">
            <CheckCircle />
          </div>
          <div>
            <p>Completed Requests</p>
            <h2>{completed}</h2>
          </div>
        </div>
      </div>

      <div className="emergency-highlight">
        <AlertTriangle size={21} />
        <div>
          <strong>Urgent Requests Need Attention</strong>
          <p>
            Review critical requests and verify blood availability
            before processing any request.
          </p>
        </div>
      </div>

      <div className="content-card">
        <div className="table-header">
          <div>
            <h2>Emergency Request Records</h2>
            <p>Review hospital requirements and update request progress.</p>
          </div>
        </div>

        <div className="filter-bar">
          <div className="search-box">
            <Search size={18} />
            <input
              type="text"
              placeholder="Search hospital, request ID or blood group..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
          </div>

          <div className="filter-select">
            <Filter size={17} />
            <select
              value={filterUrgency}
              onChange={(e) => setFilterUrgency(e.target.value)}
            >
              <option value="All">All Urgency Levels</option>
              <option value="Critical">Critical</option>
              <option value="High">High</option>
              <option value="Normal">Normal</option>
            </select>
          </div>
        </div>

        <div className="table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>Request ID</th>
                <th>Hospital</th>
                <th>Blood Group</th>
                <th>Units Required</th>
                <th>Urgency</th>
                <th>Request Date</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>

            <tbody>
              {filteredRequests.map((request) => (
                <tr key={request.id}>
                  <td>{request.id}</td>
                  <td>{request.hospital}</td>
                  <td><strong>{request.bloodGroup}</strong></td>
                  <td>{request.units} units</td>

                  <td>
                    <span className={`urgency-badge urgency-${request.urgency.toLowerCase()}`}>
                      {request.urgency}
                    </span>
                  </td>

                  <td>{request.date}</td>

                  <td>
                    <span className={`request-status status-${request.status.toLowerCase().replace(" ", "-")}`}>
                      {request.status}
                    </span>
                  </td>

                  <td>
                    <select
                      className="request-action-select"
                      value={request.status}
                      onChange={(e) => updateStatus(request.id, e.target.value)}
                      aria-label={`Update status for ${request.id}`}
                    >
                      <option value="Pending">Pending</option>
                      <option value="In Progress">In Progress</option>
                      <option value="Completed">Completed</option>
                    </select>
                  </td>
                </tr>
              ))}

              {filteredRequests.length === 0 && (
                <tr>
                  <td colSpan="8" className="empty-state">
                    No emergency requests found.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

export default Emergency;
