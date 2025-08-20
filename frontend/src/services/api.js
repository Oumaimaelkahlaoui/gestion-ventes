import axios from "axios";

const API = axios.create({ baseURL: "http://127.0.0.1:5000" });

// 🔑 Ajouter automatiquement le token si dispo
API.interceptors.request.use((req) => {
  const token = localStorage.getItem("token");
  if (token) {
    req.headers.Authorization = `Bearer ${token}`;
  }
  return req;
});

// ✅ Récupérer l'utilisateur connecté
export const getUser = () => {
  const token = localStorage.getItem("token");
  if (!token) {
    // Pas de token → éviter erreur 422
    return Promise.reject("Aucun token trouvé, utilisateur non connecté.");
  }
  return API.get("/users/me");
};

export default API;
