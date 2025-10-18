from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, RootModel

# --- Gestion d'erreurs conforme à la consigne ---
class ValidationItem(BaseModel):
    param: Optional[str] = None
    message: Optional[str] = None

class CustomValidationError(BaseModel):
    errors: List[ValidationItem] = Field(default_factory=list)

# --- Réponses ---
class JobItem(RootModel):
    """
    Placeholder générique : on ne fige PAS le schéma ici.
    On enveloppe l'objet pour ne rien inventer (aligné avec la 'Clause de précision absolue').
    """
    root: Dict[str, Any]

    def get_card_projection(self) -> Dict[str, Any]:
        """Retourne une projection 'carte' pour affichage UI."""
        def _safe_get(data, keys, default=None):
            for key in keys:
                if not isinstance(data, dict):
                    return default
                data = data.get(key)
            return data if data is not None else default

        return {
            "id": self.root.get("id"),
            "intitule": self.root.get("intitule"),
            "entreprise": _safe_get(self.root, ["entreprise", "nom"]),
            "lieu": _safe_get(self.root, ["lieuTravail", "libelle"]),
            "contrat": self.root.get("typeContrat"),
            "salaire": _safe_get(self.root, ["salaire", "libelle"]),
            "url": _safe_get(self.root, ["origineOffre", "urlOrigine"]),
        }

class SearchResponse(BaseModel):
    items: List[JobItem]
    total: Optional[int] = None
    range_start: Optional[int] = None
    range_end: Optional[int] = None

class SearchFilters(BaseModel):
    """Modèle pour les filtres de recherche, utilisé pour la validation et la conversion."""
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    distance: Optional[int] = None
    codePostal: Optional[str] = None
    commune: Optional[str] = None
    departement: Optional[str] = None
    typeContrat: Optional[str] = None
    romeCode: Optional[str] = None
    publieeDepuis: Optional[int] = None

    def to_params(self) -> Dict[str, Any]:
        """Convertit le modèle en dictionnaire de paramètres pour l'API."""
        # Pydantic v2: model_dump(exclude_none=True) est parfait pour ça.
        return self.model_dump(exclude_none=True)

