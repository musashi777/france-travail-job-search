import pytest
from models import JobItem

def test_job_item_card_projection_full():
    """Vérifie que la projection 'card' fonctionne avec des données complètes."""
    raw_data = {
        "id": "12345",
        "intitule": "Développeur Python",
        "entreprise": {"nom": "Tech Corp"},
        "lieuTravail": {"libelle": "75001 - Paris 1er"},
        "typeContrat": "CDI",
        "salaire": {"libelle": "Selon profil"},
        "origineOffre": {"urlOrigine": "https://example.com/offre/123"}
    }
    job = JobItem.model_validate(raw_data)
    projection = job.get_card_projection()
    assert projection == {
        "id": "12345",
        "intitule": "Développeur Python",
        "entreprise": "Tech Corp",
        "lieu": "75001 - Paris 1er",
        "contrat": "CDI",
        "salaire": "Selon profil",
        "url": "https://example.com/offre/123"
    }

def test_job_item_card_projection_missing_data():
    """Vérifie que la projection gère les données manquantes ou imbriquées."""
    raw_data = {
        "id": "67890",
        "intitule": "Data Analyst",
        # Pas de champ 'entreprise'
        "lieuTravail": {"libelle": "Lyon"},
        "typeContrat": "CDD",
        # 'salaire' est un champ simple, pas un objet
        "salaire": "35k€/an"
    }
    job = JobItem.model_validate(raw_data)
    projection = job.get_card_projection()
    assert projection == {
        "id": "67890",
        "intitule": "Data Analyst",
        "entreprise": None,  # Doit retourner None
        "lieu": "Lyon",
        "contrat": "CDD",
        "salaire": None,  # _safe_get doit retourner None car 'libelle' n'existe pas
        "url": None
    }

def test_safe_get_deeply_nested_missing():
    """Vérifie que _safe_get retourne None si un parent est manquant."""
    raw_data = {
        "id": "11122",
        "intitule": "Testeur",
        # 'entreprise' existe mais pas 'nom'
        "entreprise": {"raison_sociale": "ACME"}
    }
    job = JobItem.model_validate(raw_data)
    projection = job.get_card_projection()
    assert projection["entreprise"] is None
