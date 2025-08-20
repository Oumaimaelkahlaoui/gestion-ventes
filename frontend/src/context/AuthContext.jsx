import { createContext, useState, useContext, useEffect } from "react";
import axios from "axios";
import { getUser } from "../services/api"; // ⚠️ adapte le chemin

const AuthContext = createContext();

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem("token") || null);

  // 🔑 Login avec récupération du token
  const login = async ({ email, password }) => {
    try {
      // 1️⃣ Connexion
      const res = await axios.post("http://localhost:5000/auth/login", {
        email,
        password,
      });

      const accessToken = res.data.access_token;
      if (!accessToken) throw new Error("Token non reçu !");

      setToken(accessToken);
      localStorage.setItem("token", accessToken);

      // 2️⃣ Récupération du profil utilisateur
      const profile = await getUser();
      setUser(profile.data);

      return { ...res.data, user: profile.data };
    } catch (err) {
      console.error("Erreur login:", err.response?.data || err.message);
      throw new Error(err.response?.data?.message || "Erreur de connexion");
    }
  };

  // 🔓 Logout
  const logout = () => {
    setUser(null);
    setToken(null);
    localStorage.removeItem("token");
  };

  // ✅ Vérifier automatiquement le token si la page est rechargée
  useEffect(() => {
    const checkAuth = async () => {
      if (token) {
        try {
          const profile = await getUser();
          setUser(profile.data);
        } catch (err) {
          console.warn("Token expiré ou invalide → logout automatique");
          logout();
        }
      }
    };
    checkAuth();
  }, [token]);

  return (
    <AuthContext.Provider value={{ user, token, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);
