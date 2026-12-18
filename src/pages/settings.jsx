
import { useState } from "react";

import { apiRequest } from "../api";
import { useAuth } from "../authenticate/AuthenticateContext";
import {
  User,
  Lock,
  Bell,
  Settings as SettingsIcon,
  Save,
  ShieldCheck,
} from "lucide-react";

function Settings() {
  const authUser = useAuth();
  const canChangePassword = authUser?.can_change_password;
  const [profile, setProfile] = useState({
    name: "Blood Bank Administrator",
    email: "admin@hemomw.com",
    phone: "",
    role: "Administrator",
  });

  const [notifications, setNotifications] = useState({
    lowStock: true,
    expiry: true,
    emergency: true,
    donorUpdates: false,
  });

  const [passwords, setPasswords] = useState({
    current: "",
    new: "",
    confirm: "",
  });

  const [message, setMessage] = useState("");

  const handleProfileChange = (e) => {
    setProfile({ ...profile, [e.target.name]: e.target.value });
    setMessage("");
  };

  const handlePasswordChange = (e) => {
    setPasswords({ ...passwords, [e.target.name]: e.target.value });
    setMessage("");
  };

  const handleNotificationChange = (e) => {
    setNotifications({
      ...notifications,
      [e.target.name]: e.target.checked,
    });
    setMessage("");
  };

  const handleSave = async (e) => {
    e.preventDefault();

    if (passwords.new || passwords.confirm || passwords.current) {
      if (
        !passwords.current ||
        !passwords.new ||
        !passwords.confirm
      ) {
        setMessage("Please complete all password fields.");
        return;
      }

      if (passwords.new !== passwords.confirm) {
        setMessage("New password and confirmation do not match.");
        return;
      }

      if (passwords.new.length < 8) {
        setMessage("The new password needs at least 8 characters.");
        return;
      }

      try {
        const res = await apiRequest("/auth/change-password", {
          method: "POST",
          body: {
            current_password: passwords.current,
            new_password: passwords.new,
          },
        });
        setMessage(res.detail);
        setPasswords({ current: "", new: "", confirm: "" });
      } catch (err) {
        setMessage(err.message);
      }
      return;
    }

    setMessage("Your changes have been saved in this session.");
    setPasswords({ current: "", new: "", confirm: "" });
  };

  return (
    <div className="page-container">
      {/* Page Heading */}
      <div className="page-heading">
        <div>
          <h1>Settings</h1>
          <p>
            Manage your administrator profile, security, and system preferences.
          </p>
        </div>
      </div>

      <form onSubmit={handleSave}>
        {/* Profile Settings */}
        <div className="settings-card">
          <div className="settings-card-heading">
            <div className="settings-icon">
              <User />
            </div>
            <div>
              <h3>Administrator Profile</h3>
              <p>Manage your account information.</p>
            </div>
          </div>

          <div className="settings-form-grid">
            <div className="settings-field">
              <label>Full Name</label>
              <input
                type="text"
                name="name"
                value={profile.name}
                onChange={handleProfileChange}
                required
              />
            </div>

            <div className="settings-field">
              <label>Email Address</label>
              <input
                type="email"
                name="email"
                value={profile.email}
                onChange={handleProfileChange}
                required
              />
            </div>

            <div className="settings-field">
              <label>Phone Number</label>
              <input
                type="tel"
                name="phone"
                placeholder="Enter phone number"
                value={profile.phone}
                onChange={handleProfileChange}
              />
            </div>

            <div className="settings-field">
              <label>Account Role</label>
              <input
                type="text"
                value={profile.role}
                disabled
              />
            </div>
          </div>
        </div>

        {/* Password Settings (can be switched off per role with SELF_SERVICE_PASSWORD_ROLES) */}
        {canChangePassword ? (
          <div className="settings-card">
            <div className="settings-card-heading">
              <div className="settings-icon">
                <Lock />
              </div>
              <div>
                <h3>Change Password</h3>
                <p>Update your account password.</p>
              </div>
            </div>

            <div className="settings-form-grid">
              <div className="settings-field">
                <label>Current Password</label>
                <input
                  type="password"
                  name="current"
                  placeholder="Enter current password"
                  value={passwords.current}
                  onChange={handlePasswordChange}
                />
              </div>

              <div className="settings-field">
                <label>New Password</label>
                <input
                  type="password"
                  name="new"
                  placeholder="Enter new password"
                  value={passwords.new}
                  onChange={handlePasswordChange}
                />
              </div>

              <div className="settings-field">
                <label>Confirm New Password</label>
                <input
                  type="password"
                  name="confirm"
                  placeholder="Confirm new password"
                  value={passwords.confirm}
                  onChange={handlePasswordChange}
                />
              </div>
            </div>
          </div>
        ) : (
          <div className="settings-card">
            <div className="settings-card-heading">
              <div className="settings-icon">
                <Lock />
              </div>
              <div>
                <h3>Change Password</h3>
                <p>
                  Password changes for your role are handled by an administrator.
                  Ask them to set a new password for you.
                </p>
              </div>
            </div>
          </div>
        )}

        {/* Notification Settings */}
        <div className="settings-card">
          <div className="settings-card-heading">
            <div className="settings-icon">
              <Bell />
            </div>
            <div>
              <h3>Notification Preferences</h3>
              <p>Choose which alerts you want to receive.</p>
            </div>
          </div>

          <div className="notification-list">
            <label className="notification-option">
              <div>
                <strong>Low Stock Alerts</strong>
                <p>Receive alerts when blood inventory is low.</p>
              </div>
              <input
                type="checkbox"
                name="lowStock"
                checked={notifications.lowStock}
                onChange={handleNotificationChange}
              />
            </label>

            <label className="notification-option">
              <div>
                <strong>Expiry Notifications</strong>
                <p>Get notified about units approaching expiry.</p>
              </div>
              <input
                type="checkbox"
                name="expiry"
                checked={notifications.expiry}
                onChange={handleNotificationChange}
              />
            </label>

            <label className="notification-option">
              <div>
                <strong>Emergency Request Alerts</strong>
                <p>Receive updates about urgent blood requests.</p>
              </div>
              <input
                type="checkbox"
                name="emergency"
                checked={notifications.emergency}
                onChange={handleNotificationChange}
              />
            </label>

            <label className="notification-option">
              <div>
                <strong>Donor Updates</strong>
                <p>Receive updates about donor records.</p>
              </div>
              <input
                type="checkbox"
                name="donorUpdates"
                checked={notifications.donorUpdates}
                onChange={handleNotificationChange}
              />
            </label>
          </div>
        </div>

        {/* System Information */}
        <div className="settings-card">
          <div className="settings-card-heading">
            <div className="settings-icon">
              <SettingsIcon />
            </div>
            <div>
              <h3>System Information</h3>
              <p>Basic information about HemoMW.</p>
            </div>
          </div>

          <div className="system-information">
            <div>
              <span>System Name</span>
              <strong>HemoMW</strong>
            </div>
            <div>
              <span>Platform</span>
              <strong>Blood Bank Management System</strong>
            </div>
            <div>
              <span>Access Type</span>
              <strong>Authorized Staff Only</strong>
            </div>
            <div>
              <span>System Version</span>
              <strong>1.0.0</strong>
            </div>
          </div>
        </div>

        {/* Save Changes */}
        <div className="settings-footer">
          {message && (
            <p className="settings-message">{message}</p>
          )}

          <button type="submit" className="primary-btn">
            <Save size={16} />
            Save Changes
          </button>
        </div>
      </form>
    </div>
  );
}

export default Settings;
