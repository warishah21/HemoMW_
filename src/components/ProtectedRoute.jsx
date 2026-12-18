import { useEffect, useState } from "react";
import { Navigate } from "react-router-dom";
import { apiRequest } from "../api";
import { AuthenticateContext } from "../authenticate/AuthenticateContext";

function ProtectedRoute({ children }) {
  const [user, setUser] = useState(null);
  const [status, setStatus] = useState("checking");

  useEffect(() => {
    apiRequest("/auth/me")
      .then((me) => {
        setUser(me);
        setStatus("allowed");
      })
      .catch(() => setStatus("denied"));
  }, []);

  if (status === "checking") return <p style={{ padding: 24 }}>Loading...</p>;
  if (status === "denied") return <Navigate to="/" replace />;
  return <AuthenticateContext.Provider value={user}>{children}</AuthenticateContext.Provider>;
}

export default ProtectedRoute;
