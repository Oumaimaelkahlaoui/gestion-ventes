from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from datetime import datetime
import os, requests

from config import db
from models import Facture, Commande, StatutPaiementEnum
from decorators import role_required
from services.zoho_auth import get_access_token

facture_bp = Blueprint("facture_bp", __name__)
ZOHO_BOOKS_API = "https://www.zohoapis.com/books/v3/invoices"

# --------------------------
# CRUD LOCAL FACTURES
# --------------------------

@facture_bp.route("/", methods=["POST"])
@jwt_required()
@role_required(["VENDEUR", "ADMIN"])
def add_facture():
    """Créer une facture locale (et optionnellement Zoho)"""
    data = request.json
    commande = Commande.query.get_or_404(data["commande_id"])

    # Vérifier que la commande est validée
    if commande.statut != "VALIDEE":
        return jsonify({"error": "La commande n'est pas validée"}), 400

    facture = Facture(
        commande_id=data["commande_id"],
        client_id=commande.client_id,
        date_creation=datetime.utcnow(),
        statut_paiement=StatutPaiementEnum.NON_PAYE
    )

    db.session.add(facture)
    db.session.commit()

    return jsonify({"message": "Facture créée", "facture": facture.to_dict()}), 201


@facture_bp.route("/", methods=["GET"])
@jwt_required()
@role_required(["CLIENT", "VENDEUR", "ADMIN"])
def get_factures():
    factures = Facture.query.all()
    return jsonify([f.to_dict() for f in factures])


@facture_bp.route("/<int:id>", methods=["GET"])
@jwt_required()
@role_required(["CLIENT", "VENDEUR", "ADMIN"])
def get_facture(id):
    facture = Facture.query.get_or_404(id)
    return jsonify(facture.to_dict())


@facture_bp.route("/<int:id>", methods=["PUT"])
@jwt_required()
@role_required(["VENDEUR", "ADMIN"])
def update_facture(id):
    facture = Facture.query.get_or_404(id)
    data = request.json

    if "statut_paiement" in data:
        facture.statut_paiement = StatutPaiementEnum[data["statut_paiement"]]

    db.session.commit()
    return jsonify({"message": "Facture mise à jour", "facture": facture.to_dict()})


@facture_bp.route("/<int:id>", methods=["DELETE"])
@jwt_required()
@role_required(["ADMIN"])
def delete_facture(id):
    facture = Facture.query.get_or_404(id)
    db.session.delete(facture)
    db.session.commit()
    return jsonify({"message": "Facture supprimée"})


# --------------------------
# ZOHO BOOKS
# --------------------------

@facture_bp.route("/<int:id>/zoho", methods=["POST"])
@jwt_required()
@role_required(["VENDEUR", "ADMIN"])
def create_facture_zoho(id):
    """Créer la facture dans Zoho Books"""
    facture = Facture.query.get_or_404(id)
    commande = facture.commande

    org_id = os.getenv("ZOHO_ORG_ID")
    access_token = get_access_token()
    headers = {"Authorization": f"Zoho-oauthtoken {access_token}"}

    payload = {
        "customer_id": commande.client.zoho_customer_id,
        "line_items": [
            {
                "item_id": p.produit.zoho_item_id,
                "rate": p.produit.prix,
                "quantity": p.quantite
            } for p in commande.produits
        ]
    }

    r = requests.post(f"{ZOHO_BOOKS_API}?organization_id={org_id}", json=payload, headers=headers)
    if r.status_code != 201:
        return jsonify({"error": r.text}), r.status_code

    invoice_data = r.json()["invoice"]
    facture.zoho_invoice_id = invoice_data["invoice_id"]
    facture.zoho_invoice_url = invoice_data["invoice_url"]

    db.session.commit()

    return jsonify({"message": "Facture Zoho créée", "lien": facture.zoho_invoice_url})


@facture_bp.route("/<int:id>/lien", methods=["GET"])
@jwt_required()
@role_required(["CLIENT", "VENDEUR", "ADMIN"])
def get_facture_link(id):
    """Récupérer le lien de paiement Zoho"""
    facture = Facture.query.get_or_404(id)
    if not facture.zoho_invoice_url:
        return jsonify({"error": "Pas de lien Zoho pour cette facture"}), 404
    return jsonify({"lien": facture.zoho_invoice_url})


@facture_bp.route("/<int:id>/sync", methods=["PUT"])
@jwt_required()
@role_required(["VENDEUR", "ADMIN"])
def sync_facture(id):
    """Mettre à jour le statut de paiement depuis Zoho"""
    facture = Facture.query.get_or_404(id)
    if not facture.zoho_invoice_id:
        return jsonify({"error": "Facture non liée à Zoho"}), 400

    org_id = os.getenv("ZOHO_ORG_ID")
    access_token = get_access_token()
    headers = {"Authorization": f"Zoho-oauthtoken {access_token}"}

    r = requests.get(f"{ZOHO_BOOKS_API}/{facture.zoho_invoice_id}?organization_id={org_id}", headers=headers)
    if r.status_code != 200:
        return jsonify({"error": r.text}), r.status_code

    data = r.json()["invoice"]
    if data["status"].lower() == "paid":
        facture.statut_paiement = StatutPaiementEnum.PAYE
        db.session.commit()

    return jsonify({"statut": facture.statut_paiement.value})
