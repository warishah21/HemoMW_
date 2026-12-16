import { useEffect, useState } from "react";
import { UserPlus, Save } from "lucide-react";
import { apiRequest } from "../api";

const emptyForm = { full_name: "", email: "", password: "" };
function StaffManagement() {
  const [users, setUsers] = useState([]);
  const [form, setForm] = useState(emptyForm);
  const [editingId, setEditingId] = useState(null);
  const [message, setMessage] = useState("");

  const loadUsers = () =>
    apiRequest("/users")
      .then(setUsers)
      .catch((err) => setMessage(err.message));

  useEffect(() => {
    loadUsers();
  }, []);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
    setMessage("");
  };

  const startEdit = (user) => {
    setEditingId(user.id);
    setForm({ full_name: user.full_name, email: user.email, password: "" });
    setMessage("");
  };

  const cancelEdit = () => {
    setEditingId(null);
    setForm(emptyForm);
    setMessage("");
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingId) {
        const body = { full_name: form.full_name, email: form.email };
        if (form.password) body.password = form.password; 
        await apiRequest(`/users/${editingId}`, { method: "PATCH", body });
        setMessage("Staff details updated.");
      } else {
        await apiRequest("/users", { method: "POST", body: form });
        setMessage(`Account created for ${form.email}. Share the password privately.`);
      }
      setEditingId(null);
      setForm(emptyForm);
      loadUsers();
    } catch (err) {
      setMessage(
        err.status === 422
          ? "Enter a valid email and a password of at least 8 characters."
          : err.message,
      );
    }
  };

  const toggleActive = async (user) => {
    try {
      await apiRequest(`/users/${user.id}`, {
        method: "PATCH",
        body: { is_active: !user.is_active },
      });
      loadUsers();
    } catch (err) {
      setMessage(err.message);
    }
  };

  return (
    <div className="settings-card">
      <div className="settings-card-heading">
        <div className="settings-icon">
          <UserPlus />
        </div>
        <div>
          <h3>{editingId ? "Edit Staff Account" : "Register Staff Account"}</h3>
          <p>
            Only accounts created here can sign in. Staff cannot register
            themselves, and administrators are created on the server.
          </p>
        </div>
      </div>

      <form onSubmit={handleSubmit}>
        <div className="settings-form-grid">
          <div className="settings-field">
            <label>Full Name</label>
            <input name="full_name" value={form.full_name} onChange={handleChange} required />
          </div>
          <div className="settings-field">
            <label>Email Address</label>
            <input type="email" name="email" value={form.email} onChange={handleChange} required />
          </div>
          <div className="settings-field">
            <label>{editingId ? "New Password (leave blank to keep)" : "Temporary Password"}</label>
            <input
              type="text"
              name="password"
              value={form.password}
              onChange={handleChange}
              minLength={8}
              autoComplete="off"
              required={!editingId}
            />
          </div>
        </div>
        <div className="settings-footer">
          {message && <p className="settings-message">{message}</p>}
          {editingId && (
            <button type="button" className="staff-action" onClick={cancelEdit}>
              Cancel
            </button>
          )}
          <button type="submit" className="primary-btn">
            {editingId ? <Save size={16} /> : <UserPlus size={16} />}
            {editingId ? "Save Changes" : "Create Account"}
          </button>
        </div>
      </form>

      <div className="table-container">
        <table className="data-table">
          <thead>
            <tr>
              <th>Name</th>
              <th>Email</th>
              <th>Role</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {users.map((user) => (
              <tr key={user.id}>
                <td>{user.full_name}</td>
                <td>{user.email}</td>
                <td>{user.role === "admin" ? "Administrator" : "Staff"}</td>
                <td>
                  {user.is_active ? "Active" : "Disabled"}
                  {user.reset_requested && (
                    <span className="reset-flag">Password reset requested</span>
                  )}
                </td>
                <td>
                  {user.role === "admin" ? (
                    "—"
                  ) : (
                    <>
                      <button type="button" className="staff-action" onClick={() => startEdit(user)}>
                        {user.reset_requested ? "Set New Password" : "Edit"}
                      </button>
                      <button type="button" className="staff-action" onClick={() => toggleActive(user)}>
                        {user.is_active ? "Disable" : "Enable"}
                      </button>
                    </>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default StaffManagement;
