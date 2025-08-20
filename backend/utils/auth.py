import os
import requests
from dotenv import load_dotenv

# Charger variables d'environnement
load_dotenv()

ZOHO_CLIENT_ID = os.getenv("ZOHO_CLIENT_ID")
ZOHO_CLIENT_SECRET = os.getenv("ZOHO_CLIENT_SECRET")
ZOHO_REFRESH_TOKEN = os.getenv("ZOHO_REFRESH_TOKEN")
ZOHO_ACCOUNTS_URL = "https://accounts.zoho.com/oauth/v2/token"

# Variable globale pour stocker le token temporairement
ACCESS_TOKEN = None

def get_zoho_access_token():
    """
    Récupère un access token Zoho en utilisant le refresh token.
    """
    global ACCESS_TOKEN

    # Si on a déjà un token en mémoire, on le renvoie (tu peux améliorer avec expiration)
    if ACCESS_TOKEN:
        return ACCESS_TOKEN

    if not (ZOHO_CLIENT_ID and ZOHO_CLIENT_SECRET and ZOHO_REFRESH_TOKEN):
        raise Exception("❌ Variables d'environnement Zoho manquantes.")

    # Requête pour rafraîchir le token
    params = {
        "refresh_token": ZOHO_REFRESH_TOKEN,
        "client_id": ZOHO_CLIENT_ID,
        "client_secret": ZOHO_CLIENT_SECRET,
        "grant_type": "refresh_token"
    }

    response = requests.post(ZOHO_ACCOUNTS_URL, params=params)

    if response.status_code != 200:
        print("❌ Erreur récupération token Zoho :", response.text)
        return None

    data = response.json()
    ACCESS_TOKEN = data.get("access_token")
    return ACCESS_TOKEN
