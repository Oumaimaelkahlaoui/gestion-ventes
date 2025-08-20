from flask import Flask
from config import create_app, db
from flask_cors import CORS  

# Import des blueprints
from controllers.user_controller import user_bp
from controllers.produit_controller import produit_bp
from controllers.commande_controller import commande_bp
from controllers.livraison_controller import livraison_bp
from controllers.facture_controller import facture_bp
from controllers.paiement_controller import paiement_bp
from blueprints.auth import auth_bp
from models import Utilisateur, RoleEnum, StatutEnum
from extensions import bcrypt

# Création de l'application Flask
app = create_app()

# ✅ Configuration CORS complète
CORS(app, resources={r"/*": {"origins": "*"}}, supports_credentials=True)

# Enregistrement des blueprints
app.register_blueprint(user_bp, url_prefix="/users")
app.register_blueprint(produit_bp, url_prefix="/produits")
app.register_blueprint(commande_bp, url_prefix="/commandes")
app.register_blueprint(livraison_bp, url_prefix="/livraisons")
app.register_blueprint(facture_bp, url_prefix="/factures")
app.register_blueprint(paiement_bp, url_prefix="/paiements")
app.register_blueprint(auth_bp, url_prefix="/auth")

# Page d’accueil
@app.route("/")
def home():
    return "Bienvenue sur le backend de gestion des ventes !"

# Création des tables si elles n’existent pas + Admin par défaut
if __name__ == "__main__":
    with app.app_context():
        db.create_all()

        # ✅ Vérifie si un admin existe déjà
        admin = Utilisateur.query.filter_by(role=RoleEnum.ADMIN).first()
        if not admin:
            hashed_password = bcrypt.generate_password_hash("admin123").decode("utf-8")
            admin_user = Utilisateur(
                nom="Admin",
                email="admin@gmail.com",
                telephone="admin123",
                password=hashed_password,
                role=RoleEnum.ADMIN,
                statut=StatutEnum.ACTIF
            )
            db.session.add(admin_user)
            db.session.commit()
            print("✅ Admin créé : email=admin@example.com | mot de passe=admin123")

    app.run(debug=True)
