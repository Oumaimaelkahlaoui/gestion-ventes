from config import db
from enum import Enum
from datetime import datetime

class RoleEnum(str, Enum):
    ADMIN = "ADMIN"
    VENDEUR = "VENDEUR"
    CLIENT = "CLIENT"

class StatutEnum(str, Enum):
    ACTIF = "ACTIF"
    INACTIF = "INACTIF"

class Utilisateur(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    telephone = db.Column(db.String(20))
    role = db.Column(db.Enum(RoleEnum), nullable=False)
    statut = db.Column(db.Enum(StatutEnum), default=StatutEnum.ACTIF)
    password = db.Column(db.String(200), nullable=False)
    produits = db.relationship('Produit', backref='vendeur', lazy=True)
