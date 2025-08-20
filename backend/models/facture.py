from config import db
from enum import Enum
from datetime import datetime

class StatutPaiementEnum(str, Enum):
    NON_PAYE = "NON_PAYE"
    PAYE = "PAYE"

class Facture(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    lien_zoho = db.Column(db.String(200))
    statut_paiement = db.Column(db.Enum(StatutPaiementEnum), default=StatutPaiementEnum.NON_PAYE)
    commande_id = db.Column(db.Integer, db.ForeignKey('commande.id'))
    paiements = db.relationship('Paiement', backref='facture', lazy=True)
