
import React, { useState } from "react";
import {
  Plus,
  Search,
  Filter,
  Droplet,
  AlertTriangle,
  Package,
  Clock,
} from "lucide-react";

const initialInventory = [
  { id: 1, group: "A+", component: "Whole Blood", units: 24, expiry: "20 Dec 2026", status: "Available" },
  { id: 2, group: "A-", component: "Whole Blood", units: 8, expiry: "18 Dec 2026", status: "Low Stock" },
  { id: 3, group: "B+", component: "Packed RBCs", units: 18, expiry: "22 Dec 2026", status: "Available" },
  { id: 4, group: "B-", component: "Packed RBCs", units: 5, expiry: "16 Dec 2026", status: "Low Stock" },
  { id: 5, group: "AB+", component: "Plasma", units: 12, expiry: "25 Dec 2026", status: "Available" },
  { id: 6, group: "AB-", component: "Plasma", units: 3, expiry: "15 Dec 2026", status: "Critical" },
  { id: 7, group: "O+", component: "Whole Blood", units: 30, expiry: "24 Dec 2026", status: "Available" },
  { id: 8, group: "O-", component: "Packed RBCs", units: 4, expiry: "14 Dec 2026", status: "Critical" },
];

function Inventory() {
  const [inventory, setInventory] = useState(initialInventory);
  const [searchTerm, setSearchTerm] = useState("");
  const [filterGroup, setFilterGroup] = useState("All");

  const filteredInventory = inventory.filter((item) => {
    const matchesSearch =
      item.group.toLowerCase().includes(searchTerm.toLowerCase()) ||
      item.component.toLowerCase().includes(searchTerm.toLowerCase());

    const matchesGroup =
      filterGroup === "All" || item.group === filterGroup;

    return matchesSearch && matchesGroup;
  });

  const totalUnits = inventory.reduce((sum, item) => sum + item.units, 0);
  const lowStock = inventory.filter(
    (item) => item.status === "Low Stock" || item.status === "Critical"
  ).length;
  const criticalStock = inventory.filter(
    (item) => item.status === "Critical"
  ).length;

  return (
    <div className="dashboard-content inventory-page">
      <div className="page-heading">
        <div>
          <h1>Blood Inventory</h1>
          <p>Monitor blood stock levels, components, and expiry dates.</p>
        </div>

        <button
          className="primary-btn"
          onClick={() => {
            const group = window.prompt("Enter blood group (e.g. O+):");
            if (!group) return;

            const unitsInput = window.prompt("Enter number of units:");
            const units = Number(unitsInput);

            if (
              !["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"].includes(group) ||
              !Number.isInteger(units) ||
              units <= 0
            ) {
              window.alert("Please enter a valid blood group and positive whole number of units.");
              return;
            }

            setInventory((previous) => [
              ...previous,
              {
                id: Date.now(),
                group,
                component: "Whole Blood",
                units,
                expiry: "Not entered",
                status: "Available",
              },
            ]);
          }}
        >
          <Plus size={18} /> Add Stock
        </button>
      </div>

      <div className="inventory-stats">
        <div className="inventory-stat-card">
          <div className="inventory-stat-icon">
            <Droplet />
          </div>
          <div>
            <p>Total Blood Units</p>
            <h2>{totalUnits}</h2>
          </div>
        </div>

        <div className="inventory-stat-card">
          <div className="inventory-stat-icon">
            <Package />
          </div>
          <div>
            <p>Blood Groups</p>
            <h2>8</h2>
          </div>
        </div>

        <div className="inventory-stat-card">
          <div className="inventory-stat-icon warning-icon">
            <AlertTriangle />
          </div>
          <div>
            <p>Low Stock Groups</p>
            <h2>{lowStock}</h2>
          </div>
        </div>

        <div className="inventory-stat-card">
          <div className="inventory-stat-icon critical-icon">
            <Clock />
          </div>
          <div>
            <p>Critical Stock</p>
            <h2>{criticalStock}</h2>
          </div>
        </div>
      </div>

      <div className="inventory-alert">
        <AlertTriangle size={20} />
        <div>
          <strong>Inventory Attention Required</strong>
          <p>
            Some blood groups have low or critical stock levels.
            Review the records and verify them with blood-bank staff.
          </p>
        </div>
      </div>

      <div className="content-card">
        <div className="table-header">
          <div>
            <h2>Blood Stock Records</h2>
            <p>Current sample inventory by blood group and component.</p>
          </div>
        </div>

        <div className="filter-bar">
          <div className="search-box">
            <Search size={18} />
            <input
              type="text"
              placeholder="Search blood group or component..."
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
              {["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"].map((group) => (
                <option key={group} value={group}>{group}</option>
              ))}
            </select>
          </div>
        </div>

        <div className="table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>Blood Group</th>
                <th>Component</th>
                <th>Available Units</th>
                <th>Expiry Date</th>
                <th>Stock Status</th>
              </tr>
            </thead>

            <tbody>
              {filteredInventory.map((item) => (
                <tr key={item.id}>
                  <td><strong>{item.group}</strong></td>
                  <td>{item.component}</td>
                  <td>{item.units} units</td>
                  <td>{item.expiry}</td>
                  <td>
                    <span className={`status-badge ${
                      item.status === "Available"
                        ? "status-success"
                        : item.status === "Low Stock"
                        ? "status-warning"
                        : "status-critical"
                    }`}>
                      {item.status}
                    </span>
                  </td>
                </tr>
              ))}

              {filteredInventory.length === 0 && (
                <tr>
                  <td colSpan="5" className="empty-state">
                    No inventory records found.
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

export default Inventory;
