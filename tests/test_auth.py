import time
import pytest
from auth import get_valid_token, _token_cache

AUTH_URL = "https://entreprise.francetravail.fr/connexion/oauth2/access_token?realm=/partenaire"

@pytest.fixture(autouse=True)
def clear_cache_and_env(monkeypatch):
    """Nettoie le cache et l'environnement avant chaque test."""
    _token_cache["token"] = None
    _token_cache["expires_at"] = 0.0
    monkeypatch.setenv("FT_CLIENT_ID", "test_id")
    monkeypatch.setenv("FT_CLIENT_SECRET", "test_secret")

def test_get_valid_token_first_call(requests_mock):
    """Vérifie que le premier appel déclenche une requête API."""
    requests_mock.post(AUTH_URL, json={"access_token": "new_token", "expires_in": 3600})

    token = get_valid_token()

    assert token == "new_token"
    assert requests_mock.called
    assert requests_mock.call_count == 1
    assert _token_cache["token"] == "new_token"

def test_get_valid_token_uses_cache(requests_mock):
    """Vérifie qu'un token valide en cache est retourné sans appel API."""
    requests_mock.post(AUTH_URL, json={"access_token": "new_token", "expires_in": 3600})

    # Premier appel pour remplir le cache
    get_valid_token()
    assert requests_mock.call_count == 1

    # Second appel, doit utiliser le cache
    token = get_valid_token()

    assert token == "new_token"
    assert requests_mock.call_count == 1 # Pas de nouvel appel API

def test_get_valid_token_renews_expired_token(requests_mock):
    """Vérifie que le token est renouvelé s'il est expiré."""
    # Simule un token expiré dans le cache
    _token_cache["token"] = "expired_token"
    _token_cache["expires_at"] = time.time() - 100 # Expiré depuis 100s

    requests_mock.post(AUTH_URL, json={"access_token": "fresh_token", "expires_in": 3600})

    token = get_valid_token()

    assert token == "fresh_token"
    assert requests_mock.called
    assert requests_mock.call_count == 1

def test_get_valid_token_api_failure(requests_mock):
    """Vérifie que None est retourné si l'appel API échoue."""
    requests_mock.post(AUTH_URL, status_code=500)

    token = get_valid_token()

    assert token is None

def test_get_valid_token_missing_credentials(monkeypatch):
    """Vérifie qu'une exception est levée si les identifiants manquent."""
    monkeypatch.setattr("auth.FT_CLIENT_ID", None)
    with pytest.raises(ValueError, match="FT_CLIENT_ID et FT_CLIENT_SECRET doivent être définis"):
        get_valid_token()
