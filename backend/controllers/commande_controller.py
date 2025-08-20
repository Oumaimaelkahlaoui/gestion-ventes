from flask import Blueprint, request, jsonify
from config import db
from models import Commande, Produit, Utilisateur, StatutCommandeEnum
from decorators import role_required
from flask_jwt_extended import jwt_required, get_jwt_identity

commande_bp = Blueprint('commandes', __name__, url_prefix='/commandes')

@commande_bp.route('/add', methods=['POST'])
@jwt_required()
@role_required(["CLIENT", "ADMIN"])
def add_commande():
    user_id = get_jwt_identity()
    user = Utilisateur.query.get(user_id)

    data = request.json
    client_id = data['client_id']
    produit_ids = data['produit_ids']

    if user.role.value == "CLIENT" and client_id != user.id:
        return jsonify({"error": "Vous ne pouvez passer une commande que pour vous-même"}), 403

    produits = Produit.query.filter(Produit.id.in_(produit_ids)).all()
    if not produits:
        return jsonify({"error": "Produits non trouvés"}), 404

    vendeur_ids = set(p.vendeur_id for p in produits)
    if len(vendeur_ids) > 1:
        return jsonify({"error": "Tous les produits d'une commande doivent appartenir au même vendeur"}), 400
    vendeur_id = vendeur_ids.pop()

    commande = Commande(client_id=client_id, vendeur_id=vendeur_id)
    commande.produits = produits

    db.session.add(commande)
    db.session.commit()
    return jsonify({"message": "Commande ajoutée", "commande_id": commande.id})

@commande_bp.route('/', methods=['GET'])
@jwt_required()
@role_required(["CLIENT", "VENDEUR", "ADMIN"])
def get_commandes():
    user_id = get_jwt_identity()
    user = Utilisateur.query.get(user_id)

    query = Commande.query
    if user.role.value == "CLIENT":
        query = query.filter_by(client_id=user.id)
    elif user.role.value == "VENDEUR":
        query = query.filter_by(vendeur_id=user.id)

    commandes = query.all()
    result = [{
        "id": c.id,
        "date_commande": c.date_commande.strftime("%Y-%m-%d"),
        "statut": c.statut.value,
        "client_id": c.client_id,
        "client_nom": c.client.nom if c.client else None,
        "vendeur_id": c.vendeur_id,
        "vendeur_nom": c.vendeur.nom if c.vendeur else None,
        "produits": [{"id": p.id, "nom": p.nom} for p in c.produits]
    } for c in commandes]

    return jsonify(result)

@commande_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
@role_required(["VENDEUR", "ADMIN"])
def update_commande(id):
    user_id = get_jwt_identity()
    user = Utilisateur.query.get(user_id)
    commande = Commande.query.get_or_404(id)

    if user.role.value == "VENDEUR" and commande.vendeur_id != user.id:
        return jsonify({"error": "Vous ne pouvez modifier que vos commandes"}), 403

    data = request.json
    if "statut" in data:
        commande.statut = StatutCommandeEnum(data["statut"])
    db.session.commit()
    return jsonify({"message": "Commande mise à jour"})

@commande_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
@role_required(["ADMIN"])
def delete_commande(id):
    commande = Commande.query.get_or_404(id)
    db.session.delete(commande)
    db.session.commit()
    return jsonify({"message": "Commande supprimée"})
