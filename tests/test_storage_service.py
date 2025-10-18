# tests/test_storage_service.py

import json
import pytest
import storage_service

@pytest.fixture
def mock_storage_file(monkeypatch, tmp_path):
    """Fixture qui remplace le fichier de stockage par un fichier temporaire."""
    temp_file = tmp_path / "test_searches.json"
    monkeypatch.setattr(storage_service, 'STORAGE_FILE', str(temp_file))
    return str(temp_file)

def test_save_and_get_search(mock_storage_file):
    """Teste la sauvegarde et la récupération d'une recherche."""
    filters = {"lieu": "Paris", "typeContrat": "CDI"}
    storage_service.save_search("test_search", "python developer", filters)

    # Vérifie que le fichier a bien été écrit
    with open(mock_storage_file, 'r') as f:
        data = json.load(f)
        assert "test_search" in data
        assert data["test_search"]["query"] == "python developer"

    # Vérifie que la récupération fonctionne
    retrieved = storage_service.get_search("test_search")
    assert retrieved["query"] == "python developer"
    assert retrieved["filters"] == filters

def test_list_searches(mock_storage_file):
    """Teste la liste des recherches sauvegardées."""
    storage_service.save_search("search1", "query1", {})
    storage_service.save_search("search2", "query2", {})

    searches = storage_service.list_searches()
    assert "search1" in searches
    assert "search2" in searches

def test_delete_search(mock_storage_file):
    """Teste la suppression d'une recherche."""
    storage_service.save_search("to_delete", "query", {})
    assert "to_delete" in storage_service.list_searches()

    result = storage_service.delete_search("to_delete")
    assert result is True
    assert "to_delete" not in storage_service.list_searches()

def test_get_non_existent_search_raises_error():
    """Vérifie qu'une erreur est levée si la recherche n'existe pas."""
    # Assure que le fichier n'existe pas au début
    with pytest.raises(ValueError, match="Aucune recherche sauvegardée"):
        storage_service.get_search("non_existent")
