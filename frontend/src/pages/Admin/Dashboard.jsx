import React, { useEffect, useState } from "react";
import axios from "axios";

const DashboardAdmin = () => {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);

  // 🔑 récupérer le token stocké après login
  const token = localStorage.getItem("token");

  // 📌 Charger la liste des utilisateurs
  const fetchUsers = async () => {
    try {
      const res = await axios.get("http://127.0.0.1:5000/users/", {
        headers: { Authorization: `Bearer ${token}` },
      });
      setUsers(res.data);
    } catch (error) {
      console.error("Erreur récupération utilisateurs:", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchUsers();
  }, []);

  // 🔄 Changer statut vendeur
  const toggleStatut = async (id, statut) => {
    try {
      const res = await axios.put(
        `http://127.0.0.1:5000/users/vendeur/${id}/statut`,
        { statut },
        { headers: { Authorization: `Bearer ${token}` } }
      );
      alert(res.data.message);
      fetchUsers(); // recharger la liste
    } catch (error) {
      console.error("Erreur changement statut:", error);
    }
  };

  if (loading) return <p>Chargement...</p>;

  return (
    <div className="p-4">
      <h2 className="text-xl font-bold mb-4">Gestion des Utilisateurs</h2>
      <table className="table-auto border w-full text-left">
        <thead>
          <tr className="bg-gray-200">
            <th className="p-2">Nom</th>
            <th className="p-2">Email</th>
            <th className="p-2">Rôle</th>
            <th className="p-2">Statut</th>
            <th className="p-2">Action</th>
          </tr>
        </thead>
        <tbody>
          {users.map((u) => (
            <tr key={u.id} className="border-b">
              <td className="p-2">{u.nom}</td>
              <td className="p-2">{u.email}</td>
              <td className="p-2">{u.role}</td>
              <td className="p-2">{u.statut}</td>
              <td className="p-2">
                {u.role === "VENDEUR" && (
                  <>
                    {u.statut === "ACTIF" ? (
                      <button
                        className="bg-red-500 text-white px-2 py-1 rounded"
                        onClick={() => toggleStatut(u.id, "INACTIF")}
                      >
                        Désactiver
                      </button>
                    ) : (
                      <button
                        className="bg-green-500 text-white px-2 py-1 rounded"
                        onClick={() => toggleStatut(u.id, "ACTIF")}
                      >
                        Activer
                      </button>
                    )}
                  </>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

export default DashboardAdmin;
