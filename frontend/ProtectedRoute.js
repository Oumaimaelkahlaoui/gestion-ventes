import { Navigate } from "react-router-dom";

export default function ProtectedRoute({ children, role }) {
  const token = localStorage.getItem("token");
  const userRole = localStorage.getItem("role"); // récupère le rôle après login

  if (!token || userRole !== role) {
    return <Navigate to="/login" />;
  }

  return children;
}
