from flask import Blueprint, request, jsonify
from config import db
from models import Livraison, Commande, Utilisateur, StatutLivraisonEnum, RoleEnum
from datetime import datetime
from decorators import role_required
from flask_jwt_extended import jwt_required, get_jwt_identity

livraison_bp = Blueprint('livraisons', __name__, url_prefix='/livraisons')

@livraison_bp.route('/add', methods=['POST'])
@jwt_required()
@role_required(["VENDEUR", "ADMIN"])
def add_livraison():
    user_id = get_jwt_identity()
    user = Utilisateur.query.get(user_id)
    data = request.json

    commande = Commande.query.get(data["commande_id"])
    if not commande:
        return jsonify({"error": "Commande non trouvée"}), 404

    if user.role == RoleEnum.VENDEUR and commande.vendeur_id != user.id:
        return jsonify({"error": "Vous ne pouvez créer une livraison que pour vos commandes"}), 403

    livraison = Livraison(
        commande_id=commande.id,
        transporteur=data.get("transporteur"),
        code_suivi=data.get("code_suivi"),
        date_expedition=datetime.strptime(data["date_expedition"], "%Y-%m-%d") if data.get("date_expedition") else None
    )

    db.session.add(livraison)
    db.session.commit()
    return jsonify({"message": "Livraison ajoutée", "livraison_id": livraison.id})

@livraison_bp.route('/', methods=['GET'])
@jwt_required()
@role_required(["CLIENT", "VENDEUR", "ADMIN"])
def get_livraisons():
    user_id = get_jwt_identity()
    user = Utilisateur.query.get(user_id)

    query = Livraison.query.join(Commande)
    if user.role == RoleEnum.CLIENT:
        query = query.filter(Commande.client_id == user.id)
    elif user.role == RoleEnum.VENDEUR:
        query = query.filter(Commande.vendeur_id == user.id)

    livraisons = query.all()
    result = [{
        "id": l.id,
        "commande_id": l.commande_id,
        "client_id": l.commande.client_id if l.commande else None,
        "vendeur_id": l.commande.vendeur_id if l.commande else None,
        "transporteur": l.transporteur,
        "code_suivi": l.code_suivi,
        "date_expedition": l.date_expedition.strftime("%Y-%m-%d") if l.date_expedition else None,
        "statut": l.statut.value
    } for l in livraisons]

    return jsonify(result)

@livraison_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
@role_required(["VENDEUR", "ADMIN"])
def update_livraison(id):
    user_id = get_jwt_identity()
    user = Utilisateur.query.get(user_id)
    livraison = Livraison.query.get_or_404(id)

    if user.role == RoleEnum.VENDEUR and livraison.commande.vendeur_id != user.id:
        return jsonify({"error": "Vous ne pouvez modifier que vos livraisons"}), 403

    data = request.json
    livraison.transporteur = data.get("transporteur", livraison.transporteur)
    livraison.code_suivi = data.get("code_suivi", livraison.code_suivi)
    if "statut" in data:
        livraison.statut = StatutLivraisonEnum(data["statut"])
    if "date_expedition" in data:
        livraison.date_expedition = datetime.strptime(data["date_expedition"], "%Y-%m-%d")

    db.session.commit()
    return jsonify({"message": "Livraison mise à jour"})

@livraison_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
@role_required(["ADMIN"])
def delete_livraison(id):
    livraison = Livraison.query.get_or_404(id)
    db.session.delete(livraison)
    db.session.commit()
    return jsonify({"message": "Livraison supprimée"})

@livraison_bp.route('/expedier/<int:id>', methods=['PUT'])
@jwt_required()
@role_required(["VENDEUR", "ADMIN"])
def expedier_livraison(id):
    user_id = get_jwt_identity()
    user = Utilisateur.query.get(user_id)
    livraison = Livraison.query.get_or_404(id)

    if user.role == RoleEnum.VENDEUR and livraison.commande.vendeur_id != user.id:
        return jsonify({"error": "Vous ne pouvez expédier que vos livraisons"}), 403

    livraison.statut = StatutLivraisonEnum.EXPEDIEE
    livraison.date_expedition = datetime.utcnow()
    db.session.commit()
    return jsonify({"message": "Livraison marquée comme expédiée"})
