# cache_service.py

import time
from typing import Dict, Any, Tuple, Callable, TypeVar

# Cache en mémoire
_cache: Dict[Tuple, Tuple[float, Any]] = {}
_referentiel_cache: Dict[str, Tuple[float, Any]] = {}

# Temps de vie par défaut des résultats en secondes
CACHE_TTL_SECONDS = 300  # 5 minutes pour les recherches
REFERENTIEL_TTL_SECONDS = 3600  # 1 heure pour les référentiels

T = TypeVar('T')

def get_or_set(key: Tuple, func: Callable[[], T], ttl: int) -> T:
    """
    Fonction de cache générique.
    Récupère une valeur du cache par sa clé. Si la clé n'existe pas ou est expirée,
    exécute la fonction `func` pour obtenir la nouvelle valeur, la met en cache et la retourne.
    """
    if key in _cache:
        timestamp, data = _cache[key]
        if (time.time() - timestamp) < ttl:
            return data
        else:
            del _cache[key]

    # Si non trouvé ou expiré, on exécute la fonction
    new_data = func()
    _cache[key] = (time.time(), new_data)
    return new_data

# --- Fonctions spécifiques au cache de recherche ---

def _generate_search_key(query: str, filters: dict, page: int, per_page: int) -> Tuple:
    """Génère une clé unique pour une recherche."""
    sorted_filters = tuple(sorted(filters.items()))
    return ("search", query, sorted_filters, page, per_page)

def get_cached_search(query: str, filters: dict, page: int, per_page: int) -> Any | None:
    """Récupère un résultat de recherche du cache."""
    key = _generate_search_key(query, filters, page, per_page)
    if key in _cache:
        timestamp, data = _cache[key]
        if (time.time() - timestamp) < CACHE_TTL_SECONDS:
            return data
        else:
            del _cache[key]
    return None

def set_cached_search(query: str, filters: dict, page: int, per_page: int, data: Any):
    """Met en cache un résultat de recherche."""
    key = _generate_search_key(query, filters, page, per_page)
    _cache[key] = (time.time(), data)

# --- Fonctions spécifiques au cache de référentiel ---

def _generate_referentiel_key(name: str) -> Tuple:
    """Génère une clé unique pour un référentiel."""
    return ("referentiel", name)

def get_cached_referentiel(name: str) -> Any | None:
    """Récupère un référentiel du cache."""
    key = _generate_referentiel_key(name)
    if key in _cache:
        timestamp, data = _cache[key]
        if (time.time() - timestamp) < REFERENTIEL_TTL_SECONDS:
            return data
        else:
            del _cache[key]
    return None

def set_cached_referentiel(name: str, data: Any):
    """Met en cache un référentiel."""
    key = _generate_referentiel_key(name)
    _cache[key] = (time.time(), data)

def clear_cache():
    """Vide tout le cache."""
    _cache.clear()
