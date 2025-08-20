from config import db
from datetime import datetime
from enum import Enum

# Statut de la commande
class StatutCommandeEnum(str, Enum):
    EN_COURS = "EN_COURS"
    TERMINEE = "TERMINEE"

# Table d’association commande-produits
commande_produit = db.Table('commande_produit',
    db.Column('commande_id', db.Integer, db.ForeignKey('commande.id'), primary_key=True),
    db.Column('produit_id', db.Integer, db.ForeignKey('produit.id'), primary_key=True)
)

class Commande(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date_commande = db.Column(db.DateTime, default=datetime.utcnow)
    statut = db.Column(db.Enum(StatutCommandeEnum), default=StatutCommandeEnum.EN_COURS)
    client_id = db.Column(db.Integer, db.ForeignKey('utilisateur.id'))
    vendeur_id = db.Column(db.Integer, db.ForeignKey('utilisateur.id'))
    produits = db.relationship('Produit', secondary=commande_produit, backref='commandes')
