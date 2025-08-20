import { useEffect, useState } from "react";
import api from "../../services/api";

export default function Factures() {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get("/factures")
      .then(res => setRows(res.data))
      .catch(() => alert("Erreur chargement factures"))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <p>Chargement...</p>;

  return (
    <div>
      <h2>Factures</h2>
      <table border="1" cellPadding="6">
        <thead>
          <tr>
            <th>ID</th>
            <th>Commande</th>
            <th>Client</th>
            <th>Date</th>
            <th>Statut</th>
          </tr>
        </thead>
        <tbody>
          {rows.map(f => (
            <tr key={f.id}>
              <td>{f.id}</td>
              <td>{f.commande_id}</td>
              <td>{f.client_id}</td>
              <td>{f.date_creation}</td>
              <td>{f.statut_paiement}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
