import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    const email = e.target.email.value;
    const password = e.target.password.value;

    try {
      const res = await login({ email, password }); // ✅ corrige ici

      if (res.role === "ADMIN") navigate("/admin/dashboard");
      else if (res.role === "VENDEUR") navigate("/vendeur/dashboard");
      else navigate("/client/dashboard");
    } catch (err) {
      if (err.response) {
        if (err.response.status === 403) {
          alert("⚠️ Votre compte n’est pas encore activé par l’administrateur.");
        } else if (err.response.status === 401) {
          alert("❌ Email ou mot de passe incorrect.");
        } else {
          alert("Erreur serveur, réessayez plus tard.");
        }
      } else {
        alert("Impossible de se connecter au serveur.");
      }
    }
  };

  return (
    <form onSubmit={handleSubmit}>
      <input name="email" type="email" placeholder="Email" required />
      <input name="password" type="password" placeholder="Mot de passe" required />
      <button type="submit">Se connecter</button>
    </form>
  );
}
