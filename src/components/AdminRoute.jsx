import { Navigate } from "react-router-dom";
import { useAuth } from "../authenticate/AuthenticateContext";
function AdminRoute({ children }) {
  const user = useAuth();
  if (user?.role !== "admin") return <Navigate to="/dashboard" replace />;
  return children;
}

export default AdminRoute;