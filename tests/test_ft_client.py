import pytest
import requests
from ft_client import FranceTravailClient
from models import SearchResponse, SearchFilters

# On mock get_valid_token pour isoler le client de la couche d'authentification
@pytest.fixture(autouse=True)
def mock_auth(mocker):
    mocker.patch('ft_client.get_valid_token', return_value="fake_token_1234")

@pytest.fixture
def client():
    return FranceTravailClient()

def test_search_jobs_success(client, requests_mock):
    """Teste une recherche réussie avec une réponse API valide."""
    api_url = "https://api.francetravail.io/partenaire/offresdemploi/v2/offres/search"
    mock_response_data = {
        "resultats": [
            {"id": "1", "intitule": "Job 1"},
            {"id": "2", "intitule": "Job 2"}
        ]
    }
    requests_mock.get(
        api_url,
        json=mock_response_data,
        status_code=200,
        headers={"Content-Range": "items 0-1/2"}
    )

    result = client.search_jobs(query="python", start=0, end=1)

    assert isinstance(result, SearchResponse)
    assert result.total == 2
    assert len(result.items) == 2
    assert result.items[0].root["intitule"] == "Job 1"

def test_search_jobs_with_filters(client, requests_mock):
    """Teste que les filtres de lieu et de contrat sont bien passés à l'API."""
    api_url = "https://api.francetravail.io/partenaire/offresdemploi/v2/offres/search"
    requests_mock.get(api_url, json={"resultats": []}, status_code=200)

    filters = SearchFilters(codePostal="75001", typeContrat="CDI", publieeDepuis=15)
    client.search_jobs(
        query="test",
        filters=filters
    )

    assert requests_mock.called
    last_request = requests_mock.last_request
    assert last_request is not None
    assert "codePostal=75001" in last_request.url
    assert "typeContrat=CDI" in last_request.url
    assert "publieeDepuis=15" in last_request.url
    assert "motsCles=test" in last_request.url


def test_search_jobs_api_validation_error(client, requests_mock):
    """Teste la gestion d'une erreur de validation 400 de l'API."""
    api_url = "https://api.francetravail.io/partenaire/offresdemploi/v2/offres/search"
    requests_mock.get(api_url, status_code=400, json={"errors": [{"param": "range", "message": "Format invalide"}]})

    with pytest.raises(RuntimeError, match=r"ValidationError: range: Format invalide"):
        client.search_jobs(query="test", start=-1, end=-1) # Range invalide

def test_get_job_details_success(client, requests_mock):
    """Teste la récupération réussie des détails d'une offre."""
    job_id = "123XYZ"
    api_url = f"https://api.francetravail.io/partenaire/offresdemploi/v2/offres/{job_id}"
    mock_data = {"id": job_id, "intitule": "Super Job", "description": "Description détaillée..."}
    requests_mock.get(api_url, json=mock_data, status_code=200)

    # Test avec view='raw'
    details_raw = client.get_job_details(job_id=job_id, view="raw")
    assert details_raw == mock_data

    # Test avec view='card'
    details_card = client.get_job_details(job_id=job_id, view="card")
    assert details_card["id"] == job_id
    assert details_card["intitule"] == "Super Job"

def test_parse_content_range(client):
    """Teste le parsing de l'en-tête Content-Range."""
    assert client._parse_content_range("items 0-14/256") == (0, 14, 256)
    assert client._parse_content_range("0-9/10") == (0, 9, 10)
    assert client._parse_content_range(None) == (None, None, None)
    assert client._parse_content_range("invalid-header") == (None, None, None)

def test_get_referentiel_success(client, requests_mock):
    """Teste la récupération réussie d'un référentiel."""
    referentiel_name = "typeContrat"
    api_url = f"https://api.francetravail.io/partenaire/offresdemploi/v2/referentiels/{referentiel_name}"
    mock_data = [
        {"code": "CDI", "libelle": "Contrat \u00e0 Dur\u00e9e Ind\u00e9termin\u00e9e"},
        {"code": "CDD", "libelle": "Contrat \u00e0 Dur\u00e9e D\u00e9termin\u00e9e"}
    ]
    requests_mock.get(api_url, json=mock_data, status_code=200)

    result = client.get_referentiel(referentiel_name)

    assert isinstance(result, list)
    assert len(result) == 2
    assert result[0]["code"] == "CDI"
