# tests/test_geo_service.py

import pytest
from geo_service import resolve_location

GEO_API_URL = "https://api-adresse.data.gouv.fr/search/"


def test_resolve_location_arrondissement(requests_mock):
    """Teste la résolution d'une adresse précise (arrondissement)."""
    mock_response = {
        "features": [
            {"properties": {"postcode": "13008", "type": "street", "context": "13, Bouches-du-Rhône, Provence-Alpes-Côte d'Azur"}}
        ]
    }
    requests_mock.get(f"{GEO_API_URL}?q=Marseille+8e&limit=1", json=mock_response)

    result = resolve_location("Marseille 8e")
    assert result == {"codePostal": "13008"}

def test_resolve_location_departement(requests_mock):
    """Teste la résolution d'un nom de département."""
    mock_response = {
        "features": [
            {"properties": {"type": "department", "context": "13, Bouches-du-Rhône, Provence-Alpes-Côte d'Azur"}}
        ]
    }
    requests_mock.get(f"{GEO_API_URL}?q=Bouches-du-Rhone&limit=1", json=mock_response)

    result = resolve_location("Bouches-du-Rhone")
    assert result == {"departement": "13"}

def test_resolve_location_no_result(requests_mock):
    """Teste le cas où l'API Géo ne retourne aucun résultat."""
    requests_mock.get(f"{GEO_API_URL}?q=LieuInexistant&limit=1", json={"features": []})
    assert resolve_location("LieuInexistant") is None

def test_resolve_location_api_error(requests_mock):
    """Teste le cas où l'API Géo retourne une erreur."""
    requests_mock.get(f"{GEO_API_URL}?q=query&limit=1", status_code=500)
    assert resolve_location("query") is None
