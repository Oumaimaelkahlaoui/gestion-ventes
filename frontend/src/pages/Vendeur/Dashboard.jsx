import React, { useEffect, useState } from "react";
import axios from "axios";

const VendeurDashboard = () => {
  const [statut, setStatut] = useState(null);
  const [loading, setLoading] = useState(true);

  const token = localStorage.getItem("token");

  // 📌 Récupérer mon profil (statut inclus)
  const fetchProfil = async () => {
    try {
      const res = await axios.get("http://127.0.0.1:5000/users/me", {
        headers: { Authorization: `Bearer ${token}` },
      });
      setStatut(res.data.statut);
    } catch (error) {
      console.error("Erreur récupération profil vendeur:", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchProfil();
  }, []);

  if (loading) return <p>Chargement...</p>;

  if (statut !== "ACTIF") {
    return (
      <div className="p-6 text-center">
        <h2 className="text-xl font-bold text-red-500">
          🚫 Votre compte est en attente d’activation par l’administrateur.
        </h2>
        <p className="mt-2">Vous recevrez un email dès que votre compte sera validé.</p>
      </div>
    );
  }

  return (
    <div className="p-6">
      <h2 className="text-xl font-bold">Bienvenue dans votre espace vendeur 👋</h2>
      <p className="mt-2">Ici vous pourrez gérer vos produits, commandes et livraisons.</p>
      {/* ⚡ Ici tu ajoutes plus tard la gestion Produits, Commandes, Livraisons */}
    </div>
  );
};

export default VendeurDashboard;
