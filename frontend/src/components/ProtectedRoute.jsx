import { Navigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

function ProtectedRoute({ roles, children }) {
  const { user, token } = useAuth();

  // 1️⃣ Pas de token → aller au login
  if (!token) {
    return <Navigate to="/" replace />;
  }

  // 2️⃣ Token présent mais pas encore de profil (user=null) → attendre ou rediriger
  if (!user) {
    return <Navigate to="/" replace />;
  }

  // 3️⃣ Rôle non autorisé → retour à l'accueil
  if (roles && !roles.includes(user.role)) {
    return <Navigate to="/" replace />;
  }

  // ✅ Tout est bon → on affiche la page protégée
  return children;
}

export default ProtectedRoute;
