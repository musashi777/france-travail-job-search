import os

# --- URLs France Travail (source: intégration partenaire) ---
AUTH_API_URL = "https://entreprise.francetravail.fr/connexion/oauth2/access_token?realm=/partenaire"
API_BASE_URL = "https://api.francetravail.io/partenaire/offresdemploi/v2"

# --- Réseau / HTTP ---
DEFAULT_TIMEOUT = 10  # secondes
USER_AGENT = "FranceTravailMCP/1.0 (+Gemini-CLI)"

# --- Variables d'environnement ---
FT_CLIENT_ID = os.getenv("FT_CLIENT_ID")
FT_CLIENT_SECRET = os.getenv("FT_CLIENT_SECRET")

def build_scope(client_id: str) -> str:
    """
    Construit la chaîne de scopes pour l'API Offres v2.
    Ajuste si tes habilitations diffèrent.
    """
    return f"application_{client_id} api_offresdemploiv2 o2dsoffre"

