import { useCallback, useEffect, useState } from "react";
import {Plus,Search,Filter,Droplet,AlertTriangle,Package,Clock,Pencil,Trash2,} from "lucide-react";
import { apiRequest } from "../api";
import { useAuth } from "../authenticate/AuthenticateContext";

const GROUPS = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"];
const COMPONENTS = {PRBC: "Packed Red Cells",PLT: "Platelets",FFP: "Fresh Frozen Plasma",};
const UNIT_STATUSES = ["In Stock","Issued","Expired","Discarded - TTI reactive","Discarded - damaged/lipaemic/leak",];
const STOCK_BADGE = {
  Available: "status-success",
  "Reorder Soon": "status-warning",
  "Low Stock": "status-warning",
  Critical: "status-critical",
};
const PAGE_SIZE = 15;


function formatDate(iso) {
  if (!iso) return "—";
  const [y, m, d] = iso.split("-").map(Number);
  return new Date(y, m - 1, d).toLocaleDateString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
}

function Inventory() {
  const user = useAuth();
  const isAdmin = user?.role === "admin";
  const [summary, setSummary] = useState(null);
  const [guidelines, setGuidelines] = useState([]);
  const [units, setUnits] = useState({ items: [], total: 0 });
  const [message, setMessage] = useState("");
  const [searchTerm, setSearchTerm] = useState("");
  const [filterGroup, setFilterGroup] = useState("All");

  const [unitStatus, setUnitStatus] = useState("In Stock");
  const [unitGroup, setUnitGroup] = useState("All");
  const [unitComponent, setUnitComponent] = useState("All");
  const [unitSearch, setUnitSearch] = useState("");
  const [page, setPage] = useState(1);

  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({
    blood_group: "O+",
    component: "PRBC",
    collection_date: "",
    volume_ml: "",
    donor_id: "",
  });
  const [editingId, setEditingId] = useState(null);
  const [levels, setLevels] = useState({ critical: 0, min: 0, reorder: 0 });

  const loadSummary = useCallback(
    () =>
      apiRequest("/inventory/summary")
        .then(setSummary)
        .catch((err) => setMessage(err.message)),
    [],
  );

  const loadUnits = useCallback(() => {
    const params = new URLSearchParams({ page, page_size: PAGE_SIZE });
    if (unitStatus !== "All") params.set("status", unitStatus);
    if (unitGroup !== "All") params.set("blood_group", unitGroup);
    if (unitComponent !== "All") params.set("component", unitComponent);
    if (unitSearch.trim()) params.set("q", unitSearch.trim());
    return apiRequest(`/inventory/units?${params}`)
      .then(setUnits)
      .catch((err) => setMessage(err.message));
  }, [page, unitStatus, unitGroup, unitComponent, unitSearch]);

  useEffect(() => {
    loadSummary();
    apiRequest("/inventory/guidelines").then(setGuidelines).catch(() => {});
  }, [loadSummary]);

  useEffect(() => {
    loadUnits();
  }, [loadUnits]);

  const refresh = () => Promise.all([loadSummary(), loadUnits()]);

  const fail = (err) => setMessage(err.message);
  const addUnit = async (e) => {
    e.preventDefault();
    setMessage("");
    try {
      const body = {
        blood_group: form.blood_group,
        component: form.component,
        collection_date: form.collection_date,
      };
      if (form.volume_ml) body.volume_ml = Number(form.volume_ml);
      if (form.donor_id.trim()) body.donor_id = form.donor_id.trim();
      const unit = await apiRequest("/inventory/units", { method: "POST", body });
      setMessage(`Added ${unit.unit_id}, expires ${formatDate(unit.expiry_date)}.`);
      setShowForm(false);
      setForm({ ...form, volume_ml: "", donor_id: "" });
      refresh();
    } catch (err) {
      setMessage(
        err.status === 422 && !err.message.includes(" ")
          ? "Please check the entered values."
          : err.message,
      );
    }
  };

  const changeStatus = async (unit, status) => {
    if (!status) return;
    setMessage("");
    try {
      await apiRequest(`/inventory/units/${unit.unit_id}`, {
        method: "PATCH",
        body: { status },
      });
      refresh();
    } catch (err) {
      fail(err);
    }
  };

  const deleteUnit = async (unit) => {
    if (!window.confirm(`Permanently delete ${unit.unit_id}? This cannot be undone.`)) return;
    try {
      await apiRequest(`/inventory/units/${unit.unit_id}`, { method: "DELETE" });
      refresh();
    } catch (err) {
      fail(err);
    }
  };

  const startEditLevels = (row) => {
    setEditingId(row.threshold_id);
    setLevels({
      critical: row.critical_level,
      min: row.min_stock_level,
      reorder: row.reorder_level,
    });
    setMessage("");
  };

  const saveLevels = async () => {
    try {
      await apiRequest(`/inventory/thresholds/${editingId}`, {
        method: "PATCH",
        body: {
          critical_level: Number(levels.critical),
          min_stock_level: Number(levels.min),
          reorder_level: Number(levels.reorder),
        },
      });
      setEditingId(null);
      loadSummary();
    } catch (err) {
      setMessage(
        err.status === 422 && !err.message.includes(" ")
          ? "Levels must be whole numbers with critical ≤ minimum ≤ reorder."
          : err.message,
      );
    }
  };


  const rows = summary?.rows ?? [];
  const totals = summary?.totals;
  const filteredRows = rows.filter((row) => {
    const term = searchTerm.toLowerCase();
    const matchesSearch =
      row.blood_group.toLowerCase().includes(term) ||
      row.component.toLowerCase().includes(term) ||
      COMPONENTS[row.component].toLowerCase().includes(term);
    return matchesSearch && (filterGroup === "All" || row.blood_group === filterGroup);
  });
  const attention = rows.filter((r) => r.status === "Critical" || r.status === "Low Stock");
  const pageCount = Math.max(1, Math.ceil(units.total / PAGE_SIZE));

  return (
    <div className="dashboard-content inventory-page">
      <div className="page-heading">
        <div>
          <h1>
            Blood Inventory <span className="sim-badge">Simulated data</span>
          </h1>
          <p>
            Monitor blood stock levels, components, and expiry dates
            {summary && <> · stock as of {formatDate(summary.as_of)}</>}.
          </p>
        </div>

        <button className="primary-btn" onClick={() => setShowForm((open) => !open)}>
          <Plus size={18} /> Add Stock
        </button>
      </div>

      {message && <p className="inventory-message">{message}</p>}

      {showForm && (
        <form className="content-card inventory-form" onSubmit={addUnit}>
          <h2>Add a blood unit</h2>
          <div className="settings-form-grid">
            <div className="settings-field">
              <label>Blood Group</label>
              <select
                value={form.blood_group}
                onChange={(e) => setForm({ ...form, blood_group: e.target.value })}
              >
                {GROUPS.map((g) => (
                  <option key={g}>{g}</option>
                ))}
              </select>
            </div>
            <div className="settings-field">
              <label>Component</label>
              <select
                value={form.component}
                onChange={(e) => setForm({ ...form, component: e.target.value })}
              >
                {Object.entries(COMPONENTS).map(([code, name]) => (
                  <option key={code} value={code}>
                    {name}
                  </option>
                ))}
              </select>
            </div>
            <div className="settings-field">
              <label>Collection Date</label>
              <input
                type="date"
                value={form.collection_date}
                max={summary?.as_of}
                onChange={(e) => setForm({ ...form, collection_date: e.target.value })}
                required
              />
            </div>
            <div className="settings-field">
              <label>Volume (ml, optional)</label>
              <input
                type="number"
                min="20"
                max="600"
                value={form.volume_ml}
                onChange={(e) => setForm({ ...form, volume_ml: e.target.value })}
              />
            </div>
            <div className="settings-field">
              <label>Donor ID (optional)</label>
              <input
                value={form.donor_id}
                placeholder="e.g. D-000123"
                onChange={(e) => setForm({ ...form, donor_id: e.target.value })}
              />
            </div>
          </div>
          <p className="inventory-hint">
            The expiry date is calculated from the component's shelf life.
          </p>
          <div className="settings-footer">
            <button type="button" className="staff-action" onClick={() => setShowForm(false)}>
              Cancel
            </button>
            <button type="submit" className="primary-btn">
              <Plus size={16} /> Save Unit
            </button>
          </div>
        </form>
      )}

      <div className="inventory-stats">
        <div className="inventory-stat-card">
          <div className="inventory-stat-icon">
            <Droplet />
          </div>
          <div>
            <p>Usable Blood Units</p>
            <h2>{totals ? totals.usable_units.toLocaleString() : "—"}</h2>
          </div>
        </div>

        <div className="inventory-stat-card">
          <div className="inventory-stat-icon">
            <Package />
          </div>
          <div>
            <p>Expiring Within 7 Days</p>
            <h2>{totals ? totals.expiring_7d : "—"}</h2>
          </div>
        </div>

        <div className="inventory-stat-card">
          <div className="inventory-stat-icon warning-icon">
            <AlertTriangle />
          </div>
          <div>
            <p>Low Stock Items</p>
            <h2>{totals ? totals.low_rows : "—"}</h2>
          </div>
        </div>

        <div className="inventory-stat-card">
          <div className="inventory-stat-icon critical-icon">
            <Clock />
          </div>
          <div>
            <p>Critical Stock Items</p>
            <h2>{totals ? totals.critical_rows : "—"}</h2>
          </div>
        </div>
      </div>

      {attention.length > 0 && (
        <div className="inventory-alert">
          <AlertTriangle size={20} />
          <div>
            <strong>Low stock notification</strong>
            <p>
              {attention
                .slice(0, 8)
                .map((r) => `${r.blood_group} ${r.component} (${r.usable_units}, ${r.status.toLowerCase()})`)
                .join(" · ")}
              {attention.length > 8 && ` · and ${attention.length - 8} more`}
            </p>
          </div>
        </div>
      )}

      {totals?.overdue_units > 0 && (
        <div className="inventory-alert">
          <Clock size={20} />
          <div>
            <strong>{totals.overdue_units} units are past expiry but still marked In Stock</strong>
            <p>They are not counted as usable. Open Unit Records and mark them Expired.</p>
          </div>
        </div>
      )}

      <div className="content-card">
        <div className="table-header">
          <div>
            <h2>Blood Stock Records</h2>
            <p>Usable stock by blood group and component, compared with your stock levels.</p>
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
            <select value={filterGroup} onChange={(e) => setFilterGroup(e.target.value)}>
              <option value="All">All Blood Groups</option>
              {GROUPS.map((group) => (
                <option key={group} value={group}>
                  {group}
                </option>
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
                <th>Expiring 3d / 7d</th>
                <th>Next Expiry</th>
                <th>Stock Levels</th>
                <th>Stock Status</th>
              </tr>
            </thead>

            <tbody>
              {filteredRows.map((row) => (
                <tr key={row.threshold_id}>
                  <td>
                    <strong>{row.blood_group}</strong>
                  </td>
                  <td>{COMPONENTS[row.component]}</td>
                  <td>{row.usable_units} units</td>
                  <td>
                    {row.expiring_3d} / {row.expiring_7d}
                  </td>
                  <td>{formatDate(row.nearest_expiry)}</td>
                  <td>
                    {editingId === row.threshold_id ? (
                      <div className="levels-edit">
                        {[
                          ["critical", "Critical"],
                          ["min", "Min"],
                          ["reorder", "Reorder"],
                        ].map(([key, label]) => (
                          <label key={key}>
                            {label}
                            <input
                              type="number"
                              min="0"
                              value={levels[key]}
                              onChange={(e) => setLevels({ ...levels, [key]: e.target.value })}
                            />
                          </label>
                        ))}
                        <button type="button" className="staff-action" onClick={saveLevels}>
                          Save
                        </button>
                        <button
                          type="button"
                          className="staff-action"
                          onClick={() => setEditingId(null)}
                        >
                          Cancel
                        </button>
                      </div>
                    ) : (
                      <span className="levels-view">
                        {row.critical_level} / {row.min_stock_level} / {row.reorder_level}
                        <button
                          type="button"
                          className="icon-link"
                          title="Edit stock levels"
                          onClick={() => startEditLevels(row)}
                        >
                          <Pencil size={14} />
                        </button>
                      </span>
                    )}
                  </td>
                  <td>
                    <span className={`status-badge ${STOCK_BADGE[row.status]}`}>{row.status}</span>
                  </td>
                </tr>
              ))}

              {summary && filteredRows.length === 0 && (
                <tr>
                  <td colSpan="7" className="empty-state">
                    No inventory records found.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
        <p className="inventory-hint">
          Stock levels are critical / minimum / reorder. Staff can edit them.
        </p>
      </div>

      <div className="content-card">
        <div className="table-header">
          <div>
            <h2>Unit Records</h2>
            <p>Each blood unit with its collection date, expiry date and status.</p>
          </div>
        </div>

        <div className="filter-bar">
          <div className="search-box">
            <Search size={18} />
            <input
              type="text"
              placeholder="Search unit ID..."
              value={unitSearch}
              onChange={(e) => {
                setUnitSearch(e.target.value);
                setPage(1);
              }}
            />
          </div>

          {[
            [unitStatus, setUnitStatus, "All", "All Statuses", UNIT_STATUSES.map((s) => [s, s])],
            [unitGroup, setUnitGroup, "All", "All Blood Groups", GROUPS.map((g) => [g, g])],
            [
              unitComponent,
              setUnitComponent,
              "All",
              "All Components",
              Object.entries(COMPONENTS),
            ],
          ].map(([value, setter, allValue, allLabel, options]) => (
            <div className="filter-select" key={allLabel}>
              <select
                value={value}
                onChange={(e) => {
                  setter(e.target.value);
                  setPage(1);
                }}
              >
                <option value={allValue}>{allLabel}</option>
                {options.map(([val, label]) => (
                  <option key={val} value={val}>
                    {label}
                  </option>
                ))}
              </select>
            </div>
          ))}
        </div>

        <div className="table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>Unit ID</th>
                <th>Group</th>
                <th>Component</th>
                <th>Volume</th>
                <th>Collected</th>
                <th>Expiry</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {units.items.map((unit) => {
                const inStock = unit.status === "In Stock";
                return (
                  <tr key={unit.unit_id}>
                    <td>{unit.unit_id}</td>
                    <td>
                      <strong>{unit.blood_group}</strong>
                    </td>
                    <td>{unit.component}</td>
                    <td>{unit.volume_ml} ml</td>
                    <td>{formatDate(unit.collection_date)}</td>
                    <td>
                      {formatDate(unit.expiry_date)}
                      {inStock && (
                        <span
                          className={`status-badge ${
                            unit.days_left < 0
                              ? "status-critical"
                              : unit.days_left <= 3
                                ? "status-warning"
                                : "status-success"
                          }`}
                          style={{ marginLeft: 8 }}
                        >
                          {unit.days_left < 0 ? "expired" : `${unit.days_left}d left`}
                        </span>
                      )}
                    </td>
                    <td>{unit.status}</td>
                    <td>
                      <select
                        className="status-select"
                        value=""
                        onChange={(e) => changeStatus(unit, e.target.value)}
                      >
                        <option value="">Change status…</option>
                        {UNIT_STATUSES.filter((s) => s !== unit.status).map((s) => (
                          <option key={s}>{s}</option>
                        ))}
                      </select>
                      {isAdmin && (
                        <button
                          type="button"
                          className="icon-link danger"
                          title="Delete unit (admin only)"
                          onClick={() => deleteUnit(unit)}
                        >
                          <Trash2 size={14} />
                        </button>
                      )}
                    </td>
                  </tr>
                );
              })}

              {units.items.length === 0 && (
                <tr>
                  <td colSpan="8" className="empty-state">
                    No units found.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        <div className="pager">
          <span>
            {units.total.toLocaleString()} units · page {page} of {pageCount}
          </span>
          <button
            type="button"
            className="staff-action"
            disabled={page <= 1}
            onClick={() => setPage(page - 1)}
          >
            Previous
          </button>
          <button
            type="button"
            className="staff-action"
            disabled={page >= pageCount}
            onClick={() => setPage(page + 1)}
          >
            Next
          </button>
        </div>
      </div>

      {guidelines.length > 0 && (
        <div className="content-card">
          <div className="table-header">
            <div>
              <h2>Storage Guidelines</h2>
              <p>Shelf life and storage conditions for each component.</p>
            </div>
          </div>
          <div className="table-container">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Component</th>
                  <th>Storage</th>
                  <th>Shelf Life</th>
                  <th>Notes</th>
                </tr>
              </thead>
              <tbody>
                {guidelines.map((g) => (
                  <tr key={g.component_code}>
                    <td>
                      <strong>{g.component_code}</strong> · {g.component_name}
                    </td>
                    <td>{g.storage_temperature}</td>
                    <td>{g.shelf_life_days} days</td>
                    <td>{g.notes}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}

export default Inventory;
