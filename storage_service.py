# storage_service.py

import json
from typing import Dict, Any

STORAGE_FILE = "searches.json"

def _load_searches() -> Dict[str, Any]:
    """Charge les recherches depuis le fichier JSON."""
    try:
        with open(STORAGE_FILE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def _save_searches(searches: Dict[str, Any]):
    """Sauvegarde le dictionnaire des recherches dans le fichier JSON."""
    with open(STORAGE_FILE, 'w') as f:
        json.dump(searches, f, indent=2)

def save_search(name: str, query: str, filters: dict) -> Dict[str, Any]:
    """Sauvegarde ou met à jour une recherche nommée."""
    searches = _load_searches()
    search_data = {"query": query, "filters": filters}
    searches[name] = search_data
    _save_searches(searches)
    return search_data

def get_search(name: str) -> Dict[str, Any]:
    """Récupère une recherche sauvegardée par son nom."""
    searches = _load_searches()
    if name not in searches:
        raise ValueError(f"Aucune recherche sauvegardée sous le nom : '{name}'")
    return searches[name]

def list_searches() -> Dict[str, Any]:
    """Liste toutes les recherches sauvegardées."""
    return _load_searches()

def delete_search(name: str) -> bool:
    """Supprime une recherche sauvegardée."""
    searches = _load_searches()
    if name not in searches:
        return False
    del searches[name]
    _save_searches(searches)
    return True
