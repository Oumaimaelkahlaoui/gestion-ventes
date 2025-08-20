from flask import Blueprint, request, jsonify 
from config import db 
from models import Utilisateur, RoleEnum, StatutEnum 
from decorators import role_required
from extensions import bcrypt
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
import smtplib 
from email.mime.text import MIMEText 
from datetime import timedelta




user_bp = Blueprint("users", __name__)

@user_bp.route("/me", methods=["GET"])
@jwt_required()
def get_me():
    user_id = get_jwt_identity()
    user = Utilisateur.query.get(user_id)
    if not user:
        return jsonify({"error": "Utilisateur introuvable"}), 404
    
    return jsonify({
        "id": user.id,
        "nom": user.nom,
        "email": user.email,
        "role": user.role.value,
        "statut": user.statut.value,
    })
 # 📧 Fonction pour envoyer un mail
def envoyer_mail_vendeur(email, statut): 
    sujet = "Statut de votre compte vendeur"
    message = f"Bonjour,\n\nVotre compte vendeur a été {statut}.\n\nCordialement." 
    msg = MIMEText(message)
    msg['Subject'] = sujet
    msg['From'] = "noreply@monapp.com" 
    msg['To'] = email 
    try:
        with smtplib.SMTP("smtp.monmail.com", 587) as server: 
            server.starttls() 
            server.login("ton_email", "ton_mdp") 
            server.send_message(msg) 
    except Exception as e:
            print(f"Erreur envoi mail: {e}") 


# ➕ Ajouter un utilisateur 
@user_bp.route('/add', methods=['POST']) 
def add_user():
     data = request.json
     hashed_password = bcrypt.generate_password_hash(data['password']).decode('utf-8') 
     user = Utilisateur( nom=data['nom'],
                         email=data['email'], 
                         telephone=data.get('telephone'),
                        password=hashed_password, 
                        role=RoleEnum(data['role']) ) 
     db.session.add(user) 
     db.session.commit() 
     return jsonify({"message": "Utilisateur ajouté avec succès"}) 
 
# 👤 Récupérer le profil de l'utilisateur connecté


# 📜 Liste des utilisateurs (ADMIN uniquement)
@user_bp.route('/', methods=['GET'])
@jwt_required()
@role_required(["ADMIN"]) 
def get_users():
     users = Utilisateur.query.all()
     result = [{ "id": u.id, "nom": u.nom, "email": u.email, "role": u.role.value, "statut": u.statut.value } 
               for u in users] 
     return jsonify(result)
# ✏️ Mettre à jour un utilisateur (ADMIN uniquement)
@user_bp.route('/<int:id>', methods=['PUT']) 
@jwt_required() 
@role_required(["ADMIN"]) 
def update_user(id): 
    user = Utilisateur.query.get_or_404(id)
    data = request.json
    user.nom = data.get('nom', user.nom) 
    user.email = data.get('email', user.email) 
    user.telephone = data.get('telephone', user.telephone)
    if 'role' in data:
        user.role = RoleEnum(data['role']) 
        if 'statut' in data and user.role == RoleEnum.VENDEUR: 
            user.statut = StatutEnum(data['statut'])
            envoyer_mail_vendeur(user.email, user.statut.value) 
            db.session.commit() 
            return jsonify({"message": "Utilisateur mis à jour"}) 
# ❌ Supprimer un utilisateur (ADMIN uniquement)
@user_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
@role_required(["ADMIN"]) 
def delete_user(id): 
    user = Utilisateur.query.get_or_404(id) 
    db.session.delete(user) 
    db.session.commit()
    return jsonify({"message": "Utilisateur supprimé"}) 
# 🔄 Activer ou désactiver un vendeur (ADMIN uniquement)
@user_bp.route('/vendeur/<int:id>/statut', methods=['PUT'])
@jwt_required()
@role_required(["ADMIN"])
def changer_statut_vendeur(id):
    user = Utilisateur.query.get_or_404(id) 
    if user.role != RoleEnum.VENDEUR:
         return jsonify({"error": "Cet utilisateur n'est pas un vendeur"}), 400 
    data = request.json 
    if 'statut' not in data or data['statut'] not in [s.value for s in StatutEnum]:
         return jsonify({"error": "Statut invalide"}), 400 
    user.statut = StatutEnum(data['statut']) 
    db.session.commit() 
    envoyer_mail_vendeur(user.email, user.statut.value) 
    return jsonify({"message": f"Statut du vendeur mis à jour à {user.statut.value}"})
