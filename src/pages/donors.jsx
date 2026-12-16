
import React, { useState } from "react";
import { Search, Plus, Filter, Eye, Users } from "lucide-react";

const sampleDonors = [
  {
    id: "D001",
    name: "Ahmed Khan",
    bloodGroup: "O+",
    age: 25,
    hemoglobin: "14.2",
    lastDonation: "12 Oct 2026",
    status: "Eligible",
  },
  {
    id: "D002",
    name: "Sara Ahmed",
    bloodGroup: "A+",
    age: 28,
    hemoglobin: "11.2",
    lastDonation: "05 Sep 2026",
    status: "Review Required",
  },
  {
    id: "D003",
    name: "Usman Ali",
    bloodGroup: "B+",
    age: 32,
    hemoglobin: "13.8",
    lastDonation: "20 Nov 2026",
    status: "Eligible",
  },
  {
    id: "D004",
    name: "Fatima Noor",
    bloodGroup: "AB+",
    age: 24,
    hemoglobin: "10.8",
    lastDonation: "18 Aug 2026",
    status: "Review Required",
  },
];

function Donors() {
  const [searchTerm, setSearchTerm] = useState("");
  const [filterGroup, setFilterGroup] = useState("All");

  const filteredDonors = sampleDonors.filter((donor) => {
    const matchesSearch =
      donor.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      donor.id.toLowerCase().includes(searchTerm.toLowerCase());

    const matchesGroup =
      filterGroup === "All" || donor.bloodGroup === filterGroup;

    return matchesSearch && matchesGroup;
  });

  return (
    <div className="dashboard-content">
      <div className="page-heading">
        <div>
          <h1>Donor Screening</h1>
          <p>Manage donor records and review screening information.</p>
        </div>
        <button className="primary-btn">
          <Plus size={18} /> Add New Donor
        </button>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon"><Users /></div>
          <div>
            <p>Total Donors</p>
            <h2>248</h2>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon"><Users /></div>
          <div>
            <p>Eligible Records</p>
            <h2>186</h2>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon"><Users /></div>
          <div>
            <p>Require Review</p>
            <h2>32</h2>
          </div>
        </div>
      </div>

      <div className="content-card">
        <div className="table-header">
          <div>
            <h2>Donor Records</h2>
            <p>Search and review registered donor information.</p>
          </div>
        </div>

        <div className="filter-bar">
          <div className="search-box">
            <Search size={18} />
            <input
              type="text"
              placeholder="Search by donor name or ID..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
          </div>

          <div className="filter-select">
            <Filter size={17} />
            <select
              value={filterGroup}
              onChange={(e) => setFilterGroup(e.target.value)}
            >
              <option value="All">All Blood Groups</option>
              <option value="A+">A+</option>
              <option value="A-">A-</option>
              <option value="B+">B+</option>
              <option value="B-">B-</option>
              <option value="AB+">AB+</option>
              <option value="AB-">AB-</option>
              <option value="O+">O+</option>
              <option value="O-">O-</option>
            </select>
          </div>
        </div>

        <div className="table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>Donor ID</th>
                <th>Donor Name</th>
                <th>Blood Group</th>
                <th>Age</th>
                <th>Hemoglobin</th>
                <th>Last Donation</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>

            <tbody>
              {filteredDonors.map((donor) => (
                <tr key={donor.id}>
                  <td>{donor.id}</td>
                  <td>{donor.name}</td>
                  <td><strong>{donor.bloodGroup}</strong></td>
                  <td>{donor.age}</td>
                  <td>{donor.hemoglobin} g/dL</td>
                  <td>{donor.lastDonation}</td>
                  <td>
                    <span
                      className={`status-badge ${
                        donor.status === "Eligible"
                          ? "status-success"
                          : "status-warning"
                      }`}
                    >
                      {donor.status}
                    </span>
                  </td>
                  <td>
                    <button
                      className="view-btn"
                      title="View donor"
                      onClick={() => alert(`Donor: ${donor.name}`)}
                    >
                      <Eye size={17} />
                    </button>
                  </td>
                </tr>
              ))}

              {filteredDonors.length === 0 && (
                <tr>
                  <td colSpan="8" className="empty-state">
                    No donor records found.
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

export default Donors;
