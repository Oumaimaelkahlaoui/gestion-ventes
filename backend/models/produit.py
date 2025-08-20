from config import db

class Produit(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    prix = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, default=0)
    actif = db.Column(db.Boolean, default=True)
    vendeur_id = db.Column(db.Integer, db.ForeignKey('utilisateur.id'))
