# geo_service.py

import requests
from typing import Dict, Optional
from http_session import create_session_with_retries
from logger import get_logger

API_GEO_URL = "https://api-adresse.data.gouv.fr/search/"

session = create_session_with_retries()
log = get_logger(__name__)

def resolve_location(location_query: str) -> Optional[Dict[str, float]]:
    """
    Traduit une requête de localisation en langage naturel en coordonnées GPS
    (latitude, longitude) en utilisant l'API Géo du gouvernement.
    """
    if not location_query:
        return None

    try:
        resp = session.get(API_GEO_URL, params={"q": location_query, "limit": 1})
        resp.raise_for_status()
        data = resp.json()

        if not data or not data.get("features"):
            log.warning(f"L'API Géo n'a retourné aucun résultat pour '{location_query}'")
            return None

        # On prend le premier résultat, le plus pertinent
        feature = data["features"][0]
        props = feature.get("properties", {})

        # 1) Si un code postal est fourni, on le privilégie (cas: arrondissement comme "Marseille 8e")
        postcode = props.get("postcode")
        if postcode:
            return {"codePostal": str(postcode)}

        # 2) Si c'est un département, on tente d'extraire le code depuis le contexte
        if props.get("type") == "department":
            context = props.get("context", "")
            # Le format courant est "13, Bouches-du-Rhône, ..." => on récupère la partie avant la virgule
            if isinstance(context, str) and "," in context:
                dep_code = context.split(",", 1)[0].strip()
                if dep_code:
                    return {"departement": dep_code}

        # 3) Fallback GPS si disponible
        geometry = feature.get("geometry", {})
        coordinates = geometry.get("coordinates")
        if coordinates and len(coordinates) == 2:
            longitude, latitude = coordinates
            log.info(f"'{location_query}' résolu en (lat: {latitude}, lon: {longitude})")
            return {"longitude": longitude, "latitude": latitude}

        log.warning(f"Aucun code postal, département ou coordonnée GPS utilisable pour '{location_query}'.")
        return None

    except requests.RequestException as e:
        # En cas d'erreur (API Géo indisponible, etc.), on ne bloque pas la recherche
        log.error(f"Erreur lors de l'appel à l'API Géo: {e}")
        return None
