import NotificationsPanel from "../components/NotificationsPanel";
import StaffManagement from "../components/StaffManagement";


function UserManagement() {
  return (
    <div className="page-container">
      <div className="page-heading">
        <div>
          <h1>User Management</h1>
          <p>Register staff accounts and update their details.</p>
        </div>
      </div>
      <NotificationsPanel/>   
      <StaffManagement />
    </div>
  );
}

export default UserManagement;
