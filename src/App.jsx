
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";

import Login from "./pages/login";
import Dashboard from "./pages/dashboard";
import Donors from "./pages/donors";
import Inventory from "./pages/inventory";
import Emergency from "./pages/emergency";
import Forecasting from "./pages/forecasting";
import Reports from "./pages/reports";
import Settings from "./pages/settings";
import ProtectedRoute from "./components/ProtectedRoute";
import AdminRoute from "./components/AdminRoute";
import UserManagement from "./pages/userManagement";
import MainLayout from "./layouts/MainLayout";
import Explainability from "./pages/explainability";
import AIAssistant from "./pages/aiAssistant";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Login />} />

        <Route
          element={
            <ProtectedRoute>
              <MainLayout />
            </ProtectedRoute>
          }
        >
          <Route
            path="/users"
            element={
              <AdminRoute>
                <UserManagement />
              </AdminRoute>
            }
          />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/donors" element={<Donors />} />
          <Route path="/inventory" element={<Inventory />} />
          <Route path="/emergency" element={<Emergency />} />
          <Route path="/forecasting" element={<Forecasting />} />
          <Route path="/reports" element={<Reports />} />
          <Route path="/settings" element={<Settings />} />
          <Route path="/explainability" element={<Explainability />} />
          <Route path="/ai-assistant" element={<AIAssistant />} />
        </Route>

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
