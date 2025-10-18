# tests/test_server.py

import pytest
from unittest.mock import MagicMock, patch

# On doit importer le module serveur pour le tester
import server
from models import SearchResponse, JobItem, SearchFilters

@pytest.fixture
def mock_ft_client():
    """Fixture qui mock le client France Travail utilisé par le serveur."""
    with patch('server.client', autospec=True) as mock_client:
        yield mock_client

def test_find_similar_jobs_success(mock_ft_client):
    """Teste le cas nominal de find_similar_jobs."""
    original_job_id = "123A"
    original_job_data = {
        "id": original_job_id,
        "romeCode": "M1805",
        "lieuTravail": {"commune": "75101"} # Paris 1er -> dept 75
    }
    
    similar_jobs_data = [
        {"id": "456B", "intitule": "Job 2"},
        {"id": "789C", "intitule": "Job 3"},
        {"id": original_job_id, "intitule": "Job 1"}
    ]

    # Configure les mocks
    mock_ft_client.get_job_details.return_value = original_job_data
    # On simule la réponse de search_offres, pas de client.search_jobs directement
    # car la logique de l'outil est de réutiliser la fonction search_offres
    with patch('server.search_offres') as mock_search_offres:
        mock_search_offres.return_value = {"items": similar_jobs_data}

        # Appelle la fonction de l'outil
        result = server.find_similar_jobs(job_id=original_job_id, per_page=2)

        # 1. Vérifie que get_job_details a été appelé avec le bon ID
        mock_ft_client.get_job_details.assert_called_once_with(original_job_id, view="raw")

        # 2. Vérifie que search_offres a été appelé avec le bon code ROME et département
        mock_search_offres.assert_called_once()
        call_args = mock_search_offres.call_args[1]
        assert call_args["filters"]["romeCode"] == "M1805"
        assert call_args["filters"]["departement"] == "75"

        # 3. Vérifie que l'offre originale a été filtrée des résultats
        assert len(result["items"]) == 2
        assert original_job_id not in [item.get("id") for item in result["items"]]

def test_find_similar_jobs_no_rome_code(mock_ft_client):
    """Teste le cas où l'offre originale n'a pas de code ROME."""
    original_job_id = "456D"
    original_job_data = {"id": original_job_id} # Pas de romeCode
    mock_ft_client.get_job_details.return_value = original_job_data

    result = server.find_similar_jobs(job_id=original_job_id)

    assert result["status"] == "erreur"
    assert "Impossible de trouver un code ROME" in result["message"]
