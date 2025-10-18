# filters_normalizer.py
import re
from typing import Dict, Optional
from geo_mappings import (
    MARSEILLE_ARR_CP,
    MARSEILLE_POSTCODES,
    MARSEILLE_COMMUNE_INSEE,
    PARIS_ARR_CP,
    PARIS_COMMUNE_INSEE,
    LYON_ARR_CP,
    LYON_COMMUNE_INSEE,
)

def normalize_place_filters(lieu_query: Optional[str]) -> Dict[str, str]:
    """
    Convertit un 'lieu' libre (ex: "Marseille 8e") en filtres API robustes.
    Règles:
      - Si un arrondissement de Marseille est détecté -> codePostal unique (ex: 13008)
      - Si "Marseille" sans arrondissement -> commune=13055 (et on autorise post-filtrage CP 13001..13016 si besoin)
      - Sinon: ne renvoie rien (laisse la suite ou le fallback GPS décider)
    """
    if not lieu_query:
        return {}

    q = lieu_query.strip().lower()
    # retirer mots parasites et normaliser formes ('6eme'/'6ème' -> '6e')
    q = q.replace("arrondissement", " ")
    q = q.replace("ème", "e")
    q = q.replace("eme", "e")
    q = re.sub(r"\s+", " ", q)

    # Arrondissements (ordre: Marseille, Paris, Lyon) - Utiliser les codes INSEE
    if q in MARSEILLE_ARR_CP:
        # Convertir le code postal en code INSEE de l'arrondissement
        cp = MARSEILLE_ARR_CP[q]
        arr_num = int(cp[3:])  # Extraire le numéro d'arrondissement
        code_insee = f"132{arr_num:02d}"  # Code INSEE pour Marseille
        return {"commune": code_insee}
    if q in PARIS_ARR_CP:
        # Convertir le code postal en code INSEE de l'arrondissement
        cp = PARIS_ARR_CP[q]
        arr_num = int(cp[3:])  # Extraire le numéro d'arrondissement
        code_insee = f"751{arr_num:02d}"  # Code INSEE pour Paris
        return {"commune": code_insee}
    if q in LYON_ARR_CP:
        # Convertir le code postal en code INSEE de l'arrondissement
        cp = LYON_ARR_CP[q]
        arr_num = int(cp[3:])  # Extraire le numéro d'arrondissement
        code_insee = f"6938{arr_num}"  # Code INSEE pour Lyon
        return {"commune": code_insee}

    # Communes entières - Utiliser les codes INSEE des arrondissements
    if "marseille" in q:
        # Pour Marseille, utiliser le code INSEE du 1er arrondissement comme fallback
        return {"commune": "13201"}
    if "paris" in q:
        # Pour Paris, utiliser le code INSEE du 1er arrondissement comme fallback
        return {"commune": "75101"}
    if "lyon" in q:
        # Pour Lyon, utiliser le code INSEE du 1er arrondissement comme fallback
        return {"commune": "69381"}

    return {}
