import { useCallback, useEffect, useState } from "react";
import { Bell } from "lucide-react";
import { apiRequest } from "../api";

// The API sends UTC without a "Z", so add it before converting to local time
function formatTime(iso) {
  const date = new Date(/[zZ]|[+-]\d\d:\d\d$/.test(iso) ? iso : iso + "Z");
  return date.toLocaleString("en-GB", {
    day: "2-digit",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function Channel({ name, status }) {
  const kind = status === "sent" ? "ok" : status.startsWith("failed") ? "fail" : "skip";
  return (
    <span className={`notif-chip ${kind}`} title={status}>
      {name}: {kind === "fail" ? "failed" : status}
    </span>
  );
}

// Admin-only. Shows password reset and change events.
function NotificationsPanel() {
  const [data, setData] = useState({ unread: 0, items: [] });

  const load = useCallback(
    () =>
      apiRequest("/notifications")
        .then(setData)
        .catch(() => {}),
    [],
  );

  useEffect(() => {
    load();
    const timer = setInterval(load, 30000);
    return () => clearInterval(timer);
  }, [load]);

  const changed = () => {
    load();
    window.dispatchEvent(new Event("hemomw:notifications")); // refreshes the sidebar badge
  };

  const markRead = (id) => apiRequest(`/notifications/${id}/read`, { method: "POST" }).then(changed);
  const markAll = () => apiRequest("/notifications/read-all", { method: "POST" }).then(changed);

  return (
    <div className="settings-card">
      <div className="settings-card-heading">
        <div className="settings-icon">
          <Bell />
        </div>
        <div>
          <h3>Password Notifications {data.unread > 0 && <span className="nav-badge">{data.unread}</span>}</h3>
          <p>Reset requests, completed resets and password changes. No passwords are ever shown.</p>
        </div>
      </div>

      {data.items.length === 0 ? (
        <p className="inventory-hint">No notifications yet.</p>
      ) : (
        <>
          {data.unread > 0 && (
            <div className="settings-footer">
              <button type="button" className="staff-action" onClick={markAll}>
                Mark all as read
              </button>
            </div>
          )}
          <ul className="notif-list">
            {data.items.map((n) => (
              <li
                key={n.id}
                className={`notif-item ${n.read ? "" : "unread"}`}
                onClick={() => !n.read && markRead(n.id)}
              >
                <div>
                  <strong>{n.message}</strong>
                  <span className="notif-time">{formatTime(n.created_at)}</span>
                </div>
                <div className="notif-channels">
                  <Channel name="Email" status={n.email_status} />
                  <Channel name="Webhook" status={n.webhook_status} />
                </div>
              </li>
            ))}
          </ul>
        </>
      )}
    </div>
  );
}

export default NotificationsPanel;
