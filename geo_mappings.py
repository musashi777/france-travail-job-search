# geo_mappings.py
import json
from pathlib import Path

# Charger les données des arrondissements depuis le fichier JSON
arrondissements_path = Path(__file__).parent / "arrondissements.json"
with open(arrondissements_path, "r") as f:
    arrondissements_data = json.load(f)

# --- Paris ---
PARIS_POSTCODES = arrondissements_data["paris"]["postcodes"]
PARIS_COMMUNE_INSEE = arrondissements_data["paris"]["insee"]
PARIS_ARR_CP = {}
for n in range(1, len(PARIS_POSTCODES) + 1):
    cp = f"750{n:02d}"
    base = f"paris {n}"
    if n == 1:
        variants = [base, f"paris {n}er", f"paris {n}e", f"paris {n}ème"]
    else:
        variants = [base, f"paris {n}e", f"paris {n}ème"]
    for v in variants:
        PARIS_ARR_CP[v] = cp

# --- Lyon ---
LYON_POSTCODES = arrondissements_data["lyon"]["postcodes"]
LYON_COMMUNE_INSEE = arrondissements_data["lyon"]["insee"]
LYON_ARR_CP = {}
for n in range(1, len(LYON_POSTCODES) + 1):
    cp = f"690{n:02d}"
    base = f"lyon {n}"
    if n == 1:
        variants = [base, f"lyon {n}er", f"lyon {n}e", f"lyon {n}ème"]
    else:
        variants = [base, f"lyon {n}e", f"lyon {n}ème"]
    for v in variants:
        LYON_ARR_CP[v] = cp

# --- Marseille ---
MARSEILLE_POSTCODES = arrondissements_data["marseille"]["postcodes"]
MARSEILLE_COMMUNE_INSEE = arrondissements_data["marseille"]["insee"]
MARSEILLE_ARR_CP = {}
for n in range(1, len(MARSEILLE_POSTCODES) + 1):
    cp = f"130{n:02d}"
    base = f"marseille {n}"
    if n == 1:
        variants = [base, f"marseille {n}er", f"marseille {n}e", f"marseille {n}ème"]
    else:
        variants = [base, f"marseille {n}e", f"marseille {n}ème"]
    for v in variants:
        MARSEILLE_ARR_CP[v] = cp
