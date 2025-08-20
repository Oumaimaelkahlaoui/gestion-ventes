import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Layout({ children }) {
  const { role, logout } = useAuth();

  return (
    <div style={{ display: "grid", gridTemplateColumns: "220px 1fr", minHeight: "100vh" }}>
      <aside style={{ padding: 16, borderRight: "1px solid #eee" }}>
        <h3>MonApp</h3>
        <nav style={{ display: "grid", gap: 8 }}>
          <Link to="/">Accueil</Link>
          {role === "ADMIN" && (
            <>
              <Link to="/admin/produits">Produits</Link>
              <Link to="/admin/commandes">Commandes</Link>
              <Link to="/admin/factures">Factures</Link>
              <Link to="/admin/paiements">Paiements</Link>
              <Link to="/admin/users">Utilisateurs</Link>
            </>
          )}
          {role === "VENDEUR" && (
            <>
              <Link to="/vendeur/produits">Mes produits</Link>
              <Link to="/vendeur/commandes">Mes commandes</Link>
              <Link to="/vendeur/factures">Mes factures</Link>
            </>
          )}
          {role === "CLIENT" && (
            <>
              <Link to="/client/commandes">Mes commandes</Link>
              <Link to="/client/factures">Mes factures</Link>
            </>
          )}
        </nav>
        <button onClick={logout} style={{ marginTop: 16 }}>Se déconnecter</button>
      </aside>
      <main style={{ padding: 24 }}>{children}</main>
    </div>
  );
}
