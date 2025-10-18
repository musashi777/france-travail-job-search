import time
import os
from typing import Optional, Dict, Any

import requests
from dotenv import load_dotenv

from config import AUTH_API_URL, FT_CLIENT_ID, FT_CLIENT_SECRET, build_scope
from logger import get_logger

# Charge .env (dans le cwd du serveur)
load_dotenv()

# Logger
log = get_logger(__name__)

# Cache token mémoire (simple, thread-unsafe : suffisant pour un serveur MCP stdio)
_token_cache: Dict[str, Any] = {
    "token": None,        # type: Optional[str]
    "expires_at": 0.0     # epoch seconds
}

def get_valid_token() -> Optional[str]:
    """
    Retourne un Bearer token valide (avec marge de 60s).
    Renvoie None si l'appel réseau échoue.
    """
    now = time.time()
    if _token_cache["token"] and _token_cache["expires_at"] > now + 60:
        return _token_cache["token"]

    # Récupérer dynamiquement les identifiants depuis l'environnement (tests utilisent monkeypatch.setenv)
    client_id = os.getenv("FT_CLIENT_ID") or FT_CLIENT_ID
    client_secret = os.getenv("FT_CLIENT_SECRET") or FT_CLIENT_SECRET
    if not client_id or not client_secret:
        raise ValueError("FT_CLIENT_ID et FT_CLIENT_SECRET doivent être définis (via .env ou env).")

    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    data = {
        "grant_type": "client_credentials",
        "client_id": client_id,
        "client_secret": client_secret,
        "scope": build_scope(client_id),
    }

    try:
        resp = requests.post(AUTH_API_URL, headers=headers, data=data, timeout=15)
        resp.raise_for_status()
        js = resp.json()
        access_token = js.get("access_token")
        expires_in = float(js.get("expires_in", 0) or 0)
        if not access_token:
            return None
        _token_cache["token"] = access_token
        _token_cache["expires_at"] = time.time() + expires_in
        return access_token
    except requests.RequestException as e:
        # Si l'erreur est liée à des identifiants invalides (400/401), lever une ValueError explicite
        status = getattr(getattr(e, "response", None), "status_code", None)
        if status in (400, 401):
            raise ValueError("FT_CLIENT_ID et FT_CLIENT_SECRET doivent être définis (via .env ou env).")
        log.error(f"Échec de l'obtention du token OAuth2: {e}")
        return None

