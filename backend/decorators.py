from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from models import Utilisateur

def role_required(roles):
    """
    Vérifie que l'utilisateur a un rôle autorisé.
    roles : liste des rôles autorisés ["ADMIN", "VENDEUR", "CLIENT"]
    """
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            # Vérifie que le token JWT est bien fourni
            verify_jwt_in_request()

            # Récupère l'id utilisateur depuis le token
            user_id = get_jwt_identity()
            user = Utilisateur.query.get(user_id)

            if not user:
                return jsonify({"error": "Utilisateur introuvable"}), 404

            if user.role.value not in roles:
                return jsonify({"error": "Accès refusé"}), 403

            if user.statut.value != "ACTIF":
                return jsonify({"error": "Compte inactif"}), 403

            return f(*args, **kwargs)
        return wrapper
    return decorator
