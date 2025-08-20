from flask import Blueprint, request, jsonify
from config import db
from models import Paiement, Facture, StatutPaiementEnum, Utilisateur, RoleEnum
from datetime import datetime
from decorators import role_required
from flask_jwt_extended import jwt_required, get_jwt_identity
import requests

paiement_bp = Blueprint("paiement_bp", __name__, url_prefix="/paiements")

# ➕ Ajouter un paiement local
@paiement_bp.route("/add", methods=["POST"])
@jwt_required()
@role_required(["VENDEUR", "ADMIN"])
def add_paiement():
    user_id = get_jwt_identity()
    user = Utilisateur.query.get(user_id)

    data = request.json
    facture = Facture.query.get(data["facture_id"])
    if not facture:
        return jsonify({"error": "Facture non trouvée"}), 404

    if user.role == RoleEnum.VENDEUR and facture.commande.vendeur_id != user.id:
        return jsonify({"error": "Vous ne pouvez ajouter un paiement que pour vos commandes"}), 403

    paiement = Paiement(
        facture_id=facture.id,
        montant=data["montant"],
        date_paiement=datetime.utcnow(),
        statut=StatutPaiementEnum(data.get("statut", "NON_PAYE"))
    )

    if paiement.statut == StatutPaiementEnum.PAYE:
        facture.statut_paiement = StatutPaiementEnum.PAYE

    db.session.add(paiement)
    db.session.commit()
    return jsonify({"message": "Paiement ajouté avec succès"}), 201


# 📜 Lister les paiements
@paiement_bp.route("/", methods=["GET"])
@jwt_required()
@role_required(["CLIENT", "VENDEUR", "ADMIN"])
def get_paiements():
    user_id = get_jwt_identity()
    user = Utilisateur.query.get(user_id)

    query = Paiement.query
    if user.role == RoleEnum.CLIENT:
        query = query.join(Facture).filter(Facture.client_id == user.id)
    elif user.role == RoleEnum.VENDEUR:
        query = query.join(Facture).join(Facture.commande).filter(Facture.commande.vendeur_id == user.id)

    paiements = query.all()
    result = [{
        "id": p.id,
        "facture_id": p.facture_id,
        "montant": p.montant,
        "date_paiement": p.date_paiement.strftime("%Y-%m-%d") if p.date_paiement else None,
        "statut": p.statut.value
    } for p in paiements]

    return jsonify(result)


# ✏️ Mettre à jour un paiement
@paiement_bp.route("/<int:id>", methods=["PUT"])
@jwt_required()
@role_required(["VENDEUR", "ADMIN"])
def update_paiement(id):
    user_id = get_jwt_identity()
    user = Utilisateur.query.get(user_id)

    paiement = Paiement.query.get_or_404(id)
    facture = Facture.query.get(paiement.facture_id)

    if user.role == RoleEnum.VENDEUR and facture.commande.vendeur_id != user.id:
        return jsonify({"error": "Vous ne pouvez modifier que vos paiements"}), 403

    data = request.json
    paiement.montant = data.get("montant", paiement.montant)
    paiement.statut = StatutPaiementEnum(data.get("statut", paiement.statut.value))
    if paiement.statut == StatutPaiementEnum.PAYE:
        paiement.date_paiement = datetime.utcnow()
        facture.statut_paiement = StatutPaiementEnum.PAYE

    db.session.commit()
    return jsonify({"message": "Paiement mis à jour"})


# ❌ Supprimer un paiement
@paiement_bp.route("/<int:id>", methods=["DELETE"])
@jwt_required()
@role_required(["VENDEUR", "ADMIN"])
def delete_paiement(id):
    user_id = get_jwt_identity()
    user = Utilisateur.query.get(user_id)

    paiement = Paiement.query.get_or_404(id)
    facture = Facture.query.get(paiement.facture_id)

    if user.role == RoleEnum.VENDEUR and facture.commande.vendeur_id != user.id:
        return jsonify({"error": "Vous ne pouvez supprimer que vos paiements"}), 403

    db.session.delete(paiement)
    db.session.commit()
    return jsonify({"message": "Paiement supprimé"})
# 🔄 Synchroniser le paiement avec Zoho Books
@paiement_bp.route("/sync_zoho/<int:facture_id>", methods=["POST"])
@role_required(["ADMIN"])
def sync_paiement_zoho(facture_id):
    facture = Facture.query.get_or_404(facture_id)

    # Exemple pseudo-code pour récupérer le statut via Zoho API
    zoho_access_token = "TON_TOKEN_ZOHO"
    zoho_url = f"https://books.zoho.com/api/v3/invoices/{facture.zoho_id}"
    headers = {"Authorization": f"Zoho-oauthtoken {zoho_access_token}"}

    resp = requests.get(zoho_url, headers=headers)
    if resp.status_code != 200:
        return jsonify({"error": "Impossible de récupérer la facture Zoho"}), 400

    data_zoho = resp.json()
    statut_zoho = data_zoho['invoice']['status']  # 'paid' ou 'unpaid'

    # Mettre à jour le paiement local
    paiement = Paiement.query.filter_by(facture_id=facture.id).first()
    if not paiement:
        paiement = Paiement(
            facture_id=facture.id,
            montant=facture.montant,
            date_paiement=datetime.utcnow() if statut_zoho == 'paid' else None,
            statut=StatutPaiementEnum.PAYE if statut_zoho == 'paid' else StatutPaiementEnum.NON_PAYE
        )
        db.session.add(paiement)
    else:
        paiement.statut = StatutPaiementEnum.PAYE if statut_zoho == 'paid' else StatutPaiementEnum.NON_PAYE
        if statut_zoho == 'paid':
            paiement.date_paiement = datetime.utcnow()

    facture.statut_paiement = paiement.statut
    db.session.commit()

    return jsonify({"message": "Paiement synchronisé avec Zoho", "statut": paiement.statut.value})
