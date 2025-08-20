from config import db
from datetime import datetime
from enum import Enum

# Statut de la livraison
class StatutLivraisonEnum(str, Enum):
    EN_ATTENTE = "EN_ATTENTE"
    EXPEDIEE = "EXPEDIEE"

class Livraison(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    transporteur = db.Column(db.String(100))
    code_suivi = db.Column(db.String(100))
    date_expedition = db.Column(db.DateTime)
    statut = db.Column(db.Enum(StatutLivraisonEnum), default=StatutLivraisonEnum.EN_ATTENTE)
    commande_id = db.Column(db.Integer, db.ForeignKey('commande.id'))
