from config import db
from datetime import datetime
from enum import Enum

class StatutPaiementEnum(str, Enum):
    NON_PAYE = "NON_PAYE"
    PAYE = "PAYE"

class Paiement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    facture_id = db.Column(db.Integer, db.ForeignKey('facture.id'))
    montant = db.Column(db.Float)
    date_paiement = db.Column(db.DateTime, default=datetime.utcnow)
    statut = db.Column(db.Enum(StatutPaiementEnum), default=StatutPaiementEnum.NON_PAYE)
