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
    latitude: Optional[float] = Field(None, description="Latitude pour la recherche géographique.")
    longitude: Optional[float] = Field(None, description="Longitude pour la recherche géographique.")
    distance: Optional[int] = Field(None, description="Rayon de recherche en kilomètres.")
    codePostal: Optional[str] = Field(None, description="Code postal.")
    commune: Optional[str] = Field(None, description="Code INSEE de la commune.")
    departement: Optional[str] = Field(None, description="Code du département.")
    typeContrat: Optional[str] = Field(None, description="Type de contrat (CDI, CDD...).")
    romeCode: Optional[str] = Field(None, description="Code ROME du métier.")
    publieeDepuis: Optional[int] = Field(None, description="Ancienneté de l'offre en jours (1, 3, 7, 15, 30).")
    salaireMin: Optional[int] = Field(None, description="Salaire minimum annuel brut.")
    salaireMax: Optional[int] = Field(None, description="Salaire maximum annuel brut.")
    tempsPlein: Optional[bool] = Field(None, description="Filtre sur les offres à temps plein.")
    sort: Optional[int] = Field(None, description="Option de tri : 1 pour la date, 2 pour la pertinence.")

    def to_params(self) -> Dict[str, Any]:
        """Convertit le modèle en dictionnaire de paramètres pour l'API."""
        return self.model_dump(exclude_none=True)

