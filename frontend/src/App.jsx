import { Routes, Route, Navigate } from "react-router-dom";
import { useAuth } from "./context/AuthContext";
import Login from "./pages/Login";
import Register from "./pages/Register";
import DashboardAdmin from "./pages/Admin/Dashboard";
import DashboardVendeur from "./pages/Vendeur/Dashboard";
import DashboardClient from "./pages/Client/Dashboard";
import ProtectedRoute from "./components/ProtectedRoute";

function App() {
  const { user } = useAuth();

  return (
    <Routes>
      <Route path="/" element={<Login />} />
      <Route path="/register" element={<Register />} />

      {/* ADMIN */}
      <Route
        path="/admin/dashboard"
        element={
          <ProtectedRoute roles={["ADMIN"]}>
            <DashboardAdmin />
          </ProtectedRoute>
        }
      />

      {/* VENDEUR */}
      <Route
        path="/vendeur/dashboard"
        element={
          <ProtectedRoute roles={["VENDEUR"]}>
            <DashboardVendeur />
          </ProtectedRoute>
        }
      />

      {/* CLIENT */}
      <Route
        path="/client/dashboard"
        element={
          <ProtectedRoute roles={["CLIENT"]}>
            <DashboardClient />
          </ProtectedRoute>
        }
      />
    


      {/* Par défaut */}
      <Route path="*" element={<Navigate to="/" />} />
    </Routes>
  );
}

export default App;
