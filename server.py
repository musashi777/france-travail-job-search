# MCP STDIO: ne RIEN écrire sur stdout (logs => stderr)

import os
from fastmcp import FastMCP
from ft_client import FranceTravailClient
from models import SearchFilters
from geo_service import resolve_location
from filters_normalizer import normalize_place_filters
import storage_service
import cache_service
from cv_parser import extract_cv_profile
from matching import rank_offers

mcp = FastMCP()
client = FranceTravailClient()
# Stock pour l'outil de debug
_last_http_debug = {}

def _dget(d: dict, path: list[str], default=None):
    cur = d
    for p in path:
        if not isinstance(cur, dict) or p not in cur:
            return default
        cur = cur[p]
    return cur

def _project_fields(item: dict, fields: list[str]) -> dict:
    """Projections profondes type 'a.b.c' avec fallback None."""
    out = {}
    for f in fields:
        parts = f.split(".")
        val = item
        try:
            for p in parts:
                val = val[p]
            out[f] = val
        except (KeyError, TypeError):
            out[f] = None
    return out

import inspect

@mcp.tool()
def help_offres():
    """
    Retourne une documentation simplifiée des outils disponibles.
    """
    return {
        "message": "Outils disponibles pour interagir avec l'API France Travail.",
        "outils": [
            {
                "nom": "search_offres",
                "description": "Recherche d'offres d'emploi avec filtres",
                "parametres": {
                    "query": "Termes de recherche (ex: 'informatique')",
                    "filters": "Dictionnaire de filtres (salaireMin, salaireMax, tempsPlein, etc.)",
                    "page": "Numéro de page (défaut: 1)",
                    "per_page": "Résultats par page (défaut: 15)",
                    "distance": "Distance en km (optionnel)",
                    "sort": "Tri (1: date, 2: pertinence)",
                    "use_cache": "Utiliser le cache (défaut: False)",
                    "fields": "Champs à retourner",
                    "view": "Vue des résultats ('card', 'table' ou 'raw')"
                }
            },
            {
                "nom": "get_offre_details",
                "description": "Détails d'une offre spécifique",
                "parametres": {
                    "id": "ID de l'offre",
                    "view": "Format de la réponse ('raw', 'card' ou 'full')"
                }
            },
            {
                "nom": "find_similar_jobs",
                "description": "Trouve des offres similaires à une offre donnée",
                "parametres": {
                    "job_id": "ID de l'offre de référence",
                    "per_page": "Nombre de résultats à retourner (optionnel, défaut: 5)"
                }
            },
            {
                "nom": "find_and_rank_offres",
                "description": "Recherche et classe les offres en fonction d'un profil CV",
                "parametres": {
                    "query": "Termes de recherche",
                    "filters": "Filtres de recherche (optionnel)",
                    "per_page": "Nombre de résultats à analyser (optionnel, défaut: 50)",
                    "top_k": "Nombre de résultats à retourner (optionnel, défaut: 10)",
                    "cv_file_path": "Chemin vers un fichier CV (optionnel)",
                    "cv_content": "Contenu brut du CV (optionnel)",
                    "weights": "Pondérations personnalisées (optionnel)"
                }
            }
        ]
    }

@mcp.tool()
def _handle_location_logic(filters: dict) -> dict:
    """Gère la logique de localisation pour la recherche."""
    final_filters = filters.copy()
    if 'lieu' in final_filters and not any(k in final_filters for k in ['codePostal', 'commune', 'departement', 'latitude', 'longitude']):
        location_info = normalize_place_filters(final_filters['lieu'])
        if not location_info:
            location_info = resolve_location(final_filters['lieu'])
        if location_info:
            final_filters.update(location_info)
        del final_filters['lieu']
    return final_filters

@mcp.tool()
def search_offres(
    query: str,
    filters: dict | None = None,
    page: int = 1,
    per_page: int = 15,
    distance: int | None = None,
    fields: list[str] | None = None,
    view: str = "card",
    sort: int | None = None,
    use_cache: bool = False,
):
    """
    Recherche d'offres France Travail avec une logique de localisation stable.
    """
    if page < 1: page = 1
    if per_page < 1: per_page = 1
    if per_page > 150: per_page = 150

    start = (page - 1) * per_page
    end = start + per_page - 1

    final_filters = _handle_location_logic(filters or {})

    if distance is not None and 'longitude' not in final_filters and 'codePostal' not in final_filters:
        raise ValueError("Pour utiliser le paramètre 'distance', vous devez fournir un lieu avec des coordonnées ou un code postal.")

    try:
        search_params = {
            'query': query,
            'end': end,
            'filters': SearchFilters(**final_filters, distance=distance, sort=sort) if final_filters or distance or sort else None,
            'use_cache': use_cache,
        }
        sr = client.search_jobs(**search_params)
    finally:
        global _last_http_debug
        _last_http_debug = getattr(client, "last_debug_info", {})

    if sr is None:
        return {"status_code": 500, "message": "Aucune réponse de l'API France Travail", "items": []}

    # La logique de filtrage post-recherche pour les arrondissements est supprimée
    # car la nouvelle approche consiste à faire des recherches plus ciblées en amont.

    if fields:
        items_out = [_project_fields(it.root, fields) for it in sr.items]
    elif view == "card":
        items_out = [it.get_card_projection() for it in sr.items]
    else:
        items_out = [it.root for it in sr.items]

    # Construction de la réponse finale
    total_results = len(sr.items)
    response = {
        "status_code": 200,
        "message": "Recherche effectuée avec succès",
        "items": items_out,
        "pagination": {
            "total": total_results,
            "page": page,
            "per_page": per_page,
            "total_pages": (total_results + per_page - 1) // per_page if total_results > 0 else 0
        }
    }

    # Ajout des métadonnées de débogage en mode développement
    if os.environ.get("DEBUG", "false").lower() == "true":
        response["debug"] = {
            "request_params": getattr(sr, "request_params", {}) if hasattr(sr, "request_params") else {},
            "api_url": getattr(sr, "api_url", "") if hasattr(sr, "api_url") else ""
        }

    return response

def debug_last_request():
    """
    Retourne les informations de débogage de la dernière requête HTTP effectuée.
    Utile pour vérifier les paramètres envoyés à l'API.
    """
    return _last_http_debug

def get_last_http_debug():
    """Fonction de compatibilité pour le code existant"""
    return _last_http_debug


    # Construction de la sortie selon view/fields
    if fields:
        items_out = [_project_fields(it.root, fields) for it in sr.items]
    elif view == "card":
        items_out = [it.get_card_projection() for it in sr.items]
    else:
        items_out = [it.root for it in sr.items]

    return {
        "items": items_out,
        "pagination": {
            "total": sr.total if not agg_mode else None,
            "range_start": sr.range_start if not agg_mode else None,
            "range_end": sr.range_end if not agg_mode else None,
            "page": page,
            "per_page": per_page,
        },
    }

@mcp.tool()
def get_offre_details(id: str, view: str = "raw"):
    """
    Détails d'une offre par ID.

    Args:
        id: identifiant exact de l'offre
        view: 'raw' | 'card' | 'full' (full = raw)
    """
    return client.get_job_details(job_id=id, view=view)

@mcp.tool()
def get_referentiel(nom: str):
    """
    Récupère les valeurs possibles pour un filtre de recherche (référentiel).
    Exemples de noms de référentiels: "typeContrat", "natureContrat", "experience", "secteurActivite".

    Args:
        nom: Le nom exact du référentiel à consulter.
    """
    return client.get_referentiel(nom_referentiel=nom)

# --- Outils de gestion des recherches sauvegardées ---

@mcp.tool()
def save_search(name: str, query: str, filters: dict):
    """
    Sauvegarde les paramètres d'une recherche pour une réutilisation future.

    Args:
        name: Le nom à donner à la recherche (ex: "python_paris").
        query: Les mots-clés de la recherche.
        filters: Le dictionnaire de filtres (ex: {"lieu": "Paris", "typeContrat": "CDI"}).
    """
    return storage_service.save_search(name, query, filters)

@mcp.tool()
def list_searches():
    "Liste toutes les recherches qui ont été sauvegardées."
    return storage_service.list_searches()

@mcp.tool()
def delete_search(name: str):
    """
    Supprime une recherche sauvegardée par son nom.

    Args:
        name: Le nom de la recherche à supprimer.
    """
    if storage_service.delete_search(name):
        return {"status": "succès", "message": f"La recherche '{name}' a été supprimée."}
    else:
        return {"status": "erreur", "message": f"Aucune recherche nommée '{name}' trouvée."}

@mcp.tool()
def run_search(name: str, page: int = 1, per_page: int = 10, view: str = "card"):
    """
    Exécute une recherche qui a été préalablement sauvegardée.

    Args:
        name: Le nom de la recherche sauvegardée à exécuter.
        page: Le numéro de page à afficher.
        per_page: Le nombre de résultats par page.
        view: Le mode d'affichage ('card' ou 'raw').
    """
    try:
        saved_search = storage_service.get_search(name)
        # On appelle directement la fonction search_offres avec les paramètres sauvegardés
        return search_offres(
            query=saved_search["query"],
            filters=saved_search["filters"],
            page=page,
            per_page=per_page,
            view=view
        )
    except ValueError as e:
        return {"status": "erreur", "message": str(e)}

@mcp.tool()
def find_similar_jobs(job_id: str, per_page: int = 5):
    """
    Trouve des offres d'emploi similaires à une offre donnée, en se basant sur son code métier (ROME).

    Args:
        job_id: L'ID de l'offre de référence.
        per_page: Le nombre d'offres similaires à retourner.
    """
    try:
        original_job = client.get_job_details(job_id, view="raw")

        rome_code = _dget(original_job, ["romeCode"])
        if not rome_code:
            return {"status": "erreur", "message": f"Impossible de trouver un code ROME pour l'offre {job_id}."}

        departement = _dget(original_job, ["lieuTravail", "commune"])[:2]

        filters = {"romeCode": rome_code}
        if departement:
            filters["departement"] = departement

        # search_offres retourne maintenant un dictionnaire, pas un tuple
        similar_result = search_offres(
            query="",
            filters=filters,
            per_page=per_page + 1
        )

        if "items" in similar_result:
            similar_result["items"] = [j for j in similar_result["items"] if j.get("id") != job_id]
            similar_result["items"] = similar_result["items"][0:per_page]

        return similar_result

    except Exception as e:
        return {"status": "erreur", "message": f"Erreur lors de la recherche d'offres similaires : {str(e)}"}


@mcp.tool()
def debug_last_request():
    """Retourne les métadonnées de la dernière requête/réponse API pour le débogage."""
    return _last_http_debug or {"info": "Pas d’appel encore enregistré."}

@mcp.tool()
def extract_cv_profile_tool(file_path: str | None = None, content: str | None = None):
    """
    Extrait un profil structuré à partir d'un CV (PDF, DOCX ou TXT).

    Args:
        file_path: chemin vers le fichier CV local (pdf/docx/txt)
        content: contenu brut texte du CV (alternative à file_path)
    """
    return extract_cv_profile(file_path=file_path, content=content)

@mcp.tool()
def score_cv_against_offers(cv_profile: dict, offers: list[dict], top_k: int = 10, weights: dict | None = None):
    """
    Calcule un score de matching du CV contre une liste d'offres et renvoie le top_k.

    Args:
        cv_profile: Dictionnaire issu de extract_cv_profile_tool
        offers: Liste d'offres (de préférence en 'raw' avec intitule/description)
        top_k: Nombre d'offres à retourner
        weights: Pondérations personnalisées (skills/keywords/location/contract)
    """
    ranked = rank_offers(cv_profile, offers, top_k=top_k, weights=weights)
    return {"items": ranked, "count": len(ranked)}

@mcp.tool()
def find_and_rank_offres(
    query: str,
    filters: dict | None = None,
    per_page: int = 50,
    top_k: int = 10,
    cv_file_path: str | None = None,
    cv_content: str | None = None,
    weights: dict | None = None,
):
    """
    Pipeline complet: extrait le profil CV, récupère jusqu'à 50 offres, et renvoie le top_k classé avec score.
    """
    if per_page < 1:
        per_page = 1
    if per_page > 50:
        per_page = 50

    cv_profile = extract_cv_profile(file_path=cv_file_path, content=cv_content)

    # Récupérer des offres en 'raw' pour un scoring plus riche
    res = search_offres(query=query, filters=filters or {}, per_page=per_page, view="raw")
    offers = res.get("items", [])

    ranked = rank_offers(cv_profile, offers, top_k=top_k, weights=weights)
    return {
        "items": ranked,
        "source_count": len(offers),
        "top_k": len(ranked),
        "weights": weights or {},
    }

if __name__ == "__main__":
    mcp.run()
