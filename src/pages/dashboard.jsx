
import {
  Droplet,
  Users,
  AlertTriangle,
  ClipboardList,
  Activity
} from "lucide-react";

const stats = [
  {
    title: "Total Blood Units",
    value: "1,248",
    change: "+12%",
    description: "Compared to last month",
    icon: Droplet,
    color: "red"
  },
  {
    title: "Registered Donors",
    value: "856",
    change: "+8%",
    description: "Compared to last month",
    icon: Users,
    color: "pink"
  },
  {
    title: "Emergency Requests",
    value: "24",
    change: "5 pending",
    description: "Require staff attention",
    icon: ClipboardList,
    color: "orange"
  },
  {
    title: "Low Stock Alerts",
    value: "03",
    change: "Attention needed",
    description: "Blood groups running low",
    icon: AlertTriangle,
    color: "purple"
  }
];

const bloodGroups = [
  { group: "A+", units: 120, percentage: 75 },
  { group: "A-", units: 45, percentage: 35 },
  { group: "B+", units: 180, percentage: 90 },
  { group: "B-", units: 30, percentage: 25 },
  { group: "AB+", units: 85, percentage: 55 },
  { group: "AB-", units: 20, percentage: 15 },
  { group: "O+", units: 210, percentage: 95 },
  { group: "O-", units: 55, percentage: 40 }
];

export default function Dashboard() {
  return (
    <div className="dashboard-page">

      {/* TOP HEADER */}

      <header className="topbar">

        <div>
          <p className="breadcrumb">Pages / Dashboard</p>
        </div>

        <div className="admin-profile">
          <div className="admin-avatar">A</div>

          <div>
            <strong>Admin</strong>
            <span>Blood Bank Staff</span>
          </div>
        </div>

      </header>

      {/* MAIN WELCOME BANNER */}

      
<section className="welcome-section">
  <div>
    <h2>The Pulse of Life Starts Here.</h2>

    <span>
      Manage Donations, Connect Donors, and Make Every Drop Count.
    </span>
  </div>

  <Activity size={55} />
</section>


      {/* STATISTICS CARDS */}

      <section className="stats-grid">

        {stats.map((item) => {
          const Icon = item.icon;

          return (
            <div className="stat-card" key={item.title}>

              <div className={`stat-icon ${item.color}`}>
                <Icon size={23} />
              </div>

              <p>{item.title}</p>

              <h2>{item.value}</h2>

              <span>
                {item.change} · {item.description}
              </span>

            </div>
          );
        })}

      </section>

      {/* INVENTORY AND ALERTS */}

      <section className="dashboard-grid">

        {/* BLOOD INVENTORY */}

        <div className="dashboard-card inventory-card">

          <div className="card-heading">

            <div>
              <h3>Blood Inventory</h3>
              <p>Current available units by blood group</p>
            </div>

            <Droplet color="#d93650" size={24} />

          </div>

          <div className="blood-list">

            {bloodGroups.map((blood) => (
              <div className="blood-row" key={blood.group}>

                <strong>{blood.group}</strong>

                <div className="progress-track">
                  <div
                    className="progress-fill"
                    style={{ width: `${blood.percentage}%` }}
                  />
                </div>

                <span>{blood.units} units</span>

              </div>
            ))}

          </div>

        </div>

        {/* OPERATIONAL ALERTS */}

        <div className="dashboard-card alerts-card">

          <div className="card-heading">

            <div>
              <h3>Attention Required</h3>
              <p>Important operational alerts</p>
            </div>

            <AlertTriangle color="#e49a36" size={24} />

          </div>

          <div className="alert-item">

            <span className="alert-dot red-dot" />

            <div>
              <strong>Low O- Blood Stock</strong>
              <p>Only 55 units currently available.</p>
            </div>

          </div>

          <div className="alert-item">

            <span className="alert-dot orange-dot" />

            <div>
              <strong>Pending Emergency Requests</strong>
              <p>5 requests awaiting staff review.</p>
            </div>

          </div>

          <div className="alert-item">

            <span className="alert-dot pink-dot" />

            <div>
              <strong>Upcoming Expiries</strong>
              <p>Review units approaching expiry.</p>
            </div>

          </div>

        </div>

      </section>

      {/* RECENT EMERGENCY REQUESTS */}

      <section className="dashboard-card requests-card">

        <div className="card-heading">

          <div>
            <h3>Recent Emergency Requests</h3>
            <p>Latest blood requirements submitted to the system</p>
          </div>

          <button className="view-all-btn">
            View All
          </button>

        </div>

        <div className="table-wrapper">

          <table>

            <thead>
              <tr>
                <th>Request ID</th>
                <th>Blood Group</th>
                <th>Units Required</th>
                <th>Priority</th>
                <th>Status</th>
              </tr>
            </thead>

            <tbody>

              <tr>
                <td>#REQ-001</td>
                <td>O-</td>
                <td>3</td>
                <td>
                  <span className="priority urgent">Urgent</span>
                </td>
                <td>
                  <span className="status pending">Pending</span>
                </td>
              </tr>

              <tr>
                <td>#REQ-002</td>
                <td>A+</td>
                <td>2</td>
                <td>
                  <span className="priority normal">Normal</span>
                </td>
                <td>
                  <span className="status approved">Approved</span>
                </td>
              </tr>

              <tr>
                <td>#REQ-003</td>
                <td>B+</td>
                <td>4</td>
                <td>
                  <span className="priority urgent">Urgent</span>
                </td>
                <td>
                  <span className="status pending">Pending</span>
                </td>
              </tr>

            </tbody>

          </table>

        </div>

      </section>

      {/* FOOTER */}

      <footer className="dashboard-footer">
        HemoMW · Blood Bank Intelligence System
      </footer>

    </div>
  );
}
