from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from datetime import timedelta
from models import Utilisateur, RoleEnum, StatutEnum
from extensions import bcrypt, jwt
import re
from flask_cors import cross_origin
from config import db

auth_bp = Blueprint("auth", __name__)

# ==========================
# Vérification email valide
# ==========================
def valid_email(email):
    return re.match(r"[^@]+@[^@]+\.[^@]+", email)

# ==========================
# ROUTE REGISTER
# ==========================
@auth_bp.route("/register", methods=["POST"])
@cross_origin(origin="http://localhost:5173", headers=["Content-Type", "Authorization"])
def register():
    data = request.json

    if not data:
        return jsonify({"error": "Requête invalide"}), 400

    # Récupération du rôle
    role_str = data.get("role", "CLIENT").upper()  # par défaut CLIENT

    try:
        role = next(r for r in RoleEnum if r.value.upper() == role_str)
    except StopIteration:
        return jsonify({"error": "Rôle invalide"}), 400

    # Vérification email
    email = data.get("email")
    if not email or not valid_email(email):
        return jsonify({"error": "Email invalide"}), 400

    # Vérifier si email déjà utilisé
    if Utilisateur.query.filter_by(email=email).first():
        return jsonify({"error": "Email déjà utilisé"}), 409

    # Mot de passe obligatoire
    password = data.get("password")
    if not password:
        return jsonify({"error": "Mot de passe requis"}), 400

    hashed = bcrypt.generate_password_hash(password).decode("utf-8")

    # Définition du statut
    statut = StatutEnum.ACTIF if role.value.upper() == "CLIENT" else StatutEnum.INACTIF

    # Création de l'utilisateur
    user = Utilisateur(
        nom=data.get("nom", ""),
        email=email,
        telephone=data.get("telephone"),
        password=hashed,
        role=role,
        statut=statut
    )

    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "Inscription réussie", "statut": statut.value}), 201

# ==========================
# ROUTE LOGIN
# ==========================
@auth_bp.route("/login", methods=["POST"])
@cross_origin(origin="http://localhost:5173", headers=["Content-Type", "Authorization"])
def login():
    data = request.json

    if not data:
        return jsonify({"error": "Requête invalide"}), 400

    user = Utilisateur.query.filter_by(email=data.get("email")).first()
    if not user:
        return jsonify({"error": "Identifiants invalides"}), 401

    if not bcrypt.check_password_hash(user.password, data.get("password", "")):
        return jsonify({"error": "Identifiants invalides"}), 401

    if user.statut != StatutEnum.ACTIF:
        return jsonify({
            "msg": "Compte non activé. Veuillez attendre la validation par l'administrateur."
        }), 403

    token = create_access_token(identity=user.id, expires_delta=timedelta(hours=8))

    return jsonify({
        "access_token": token,
        "id": user.id,
        "role": user.role.value,
        "nom": user.nom
    }), 200
