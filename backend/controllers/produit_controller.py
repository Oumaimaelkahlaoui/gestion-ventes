from flask import Blueprint, request, jsonify
from config import db
from models import Produit, Utilisateur, RoleEnum
from decorators import role_required
from flask_jwt_extended import jwt_required, get_jwt_identity

produit_bp = Blueprint('produits', __name__, url_prefix='/produits')

# ➕ Ajouter un produit (VENDEUR ou ADMIN)
@produit_bp.route('/add', methods=['POST'])
@jwt_required()
@role_required(["VENDEUR", "ADMIN"])
def add_produit():
    user_id = get_jwt_identity()
    user = Utilisateur.query.get(user_id)
    data = request.json

    if user.role == RoleEnum.VENDEUR:
        data['vendeur_id'] = user.id  # VENDEUR crée uniquement pour lui

    produit = Produit(
        nom=data['nom'],
        description=data.get('description'),
        prix=data['prix'],
        stock=data.get('stock', 0),
        vendeur_id=data['vendeur_id'],
        actif=data.get('actif', True)
    )
    db.session.add(produit)
    db.session.commit()
    return jsonify({"message": "Produit ajouté avec succès"})

# 📜 Lister produits
@produit_bp.route('/', methods=['GET'])
@jwt_required()
@role_required(["VENDEUR", "CLIENT", "ADMIN"])
def get_produits():
    user_id = get_jwt_identity()
    user = Utilisateur.query.get(user_id)
    query = Produit.query

    if user.role == RoleEnum.VENDEUR:
        query = query.filter_by(vendeur_id=user.id)
    elif user.role == RoleEnum.CLIENT:
        query = query.filter_by(actif=True)

    produits = query.all()
    return jsonify([{
        "id": p.id,
        "nom": p.nom,
        "description": p.description,
        "prix": p.prix,
        "stock": p.stock,
        "vendeur_id": p.vendeur_id,
        "actif": p.actif
    } for p in produits])

# ✏️ Mettre à jour un produit
@produit_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
@role_required(["VENDEUR", "ADMIN"])
def update_produit(id):
    user_id = get_jwt_identity()
    user = Utilisateur.query.get(user_id)
    produit = Produit.query.get_or_404(id)

    if user.role == RoleEnum.VENDEUR and produit.vendeur_id != user.id:
        return jsonify({"error": "Vous ne pouvez modifier que vos produits"}), 403

    data = request.json
    produit.nom = data.get('nom', produit.nom)
    produit.description = data.get('description', produit.description)
    produit.prix = data.get('prix', produit.prix)
    produit.stock = data.get('stock', produit.stock)
    produit.actif = data.get('actif', produit.actif)
    db.session.commit()
    return jsonify({"message": "Produit mis à jour"})

# ❌ Supprimer un produit
@produit_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
@role_required(["VENDEUR", "ADMIN"])
def delete_produit(id):
    user_id = get_jwt_identity()
    user = Utilisateur.query.get(user_id)
    produit = Produit.query.get_or_404(id)

    if user.role == RoleEnum.VENDEUR and produit.vendeur_id != user.id:
        return jsonify({"error": "Vous ne pouvez supprimer que vos produits"}), 403

    db.session.delete(produit)
    db.session.commit()
    return jsonify({"message": "Produit supprimé"})
