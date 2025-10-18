# cache_service.py

import time
from typing import Dict, Any, Tuple

# Cache en mémoire
_cache: Dict[Tuple, Dict[str, Any]] = {}

# Temps de vie par défaut des résultats en secondes (5 minutes)
CACHE_TTL_SECONDS = 300

def _generate_key(query: str, filters: dict, page: int, per_page: int) -> Tuple:
    """
    Génère une clé unique et hashable pour une recherche.
    Les dictionnaires de filtres sont triés pour assurer une clé cohérente.
    """
    sorted_filters = tuple(sorted(filters.items()))
    return (query, sorted_filters, page, per_page)

def get_cached_result(query: str, filters: dict, page: int, per_page: int) -> Dict[str, Any] | None:
    """
    Tente de récupérer un résultat depuis le cache.
    Retourne None si non trouvé ou expiré.
    """
    key = _generate_key(query, filters, page, per_page)
    if key in _cache:
        timestamp, data = _cache[key]
        if (time.time() - timestamp) < CACHE_TTL_SECONDS:
            return data
        else:
            # Le résultat est expiré, on le retire du cache
            del _cache[key]
    return None

def set_cached_result(query: str, filters: dict, page: int, per_page: int, data: Dict[str, Any]):
    """
    Stocke un résultat dans le cache avec le timestamp actuel.
    """
    key = _generate_key(query, filters, page, per_page)
    _cache[key] = (time.time(), data)

def clear_cache():
    """
    Vide le cache.
    """
    _cache.clear()
