# geo_mappings.py

MARSEILLE_POSTCODES = [f"130{n:02d}" for n in range(1, 17)]  # 13001..13016
MARSEILLE_ARR_CP = {}
for n in range(1, 17):
    cp = f"130{n:02d}"
    base = f"marseille {n}"
    if n == 1:
        variants = [base, f"marseille {n}er", f"marseille {n}e", f"marseille {n}ème"]
    else:
        variants = [base, f"marseille {n}e", f"marseille {n}ème"]
    for v in variants:
        MARSEILLE_ARR_CP[v] = cp
MARSEILLE_COMMUNE_INSEE = "13055"  # commune mère

# --- Paris ---
PARIS_ARR_CP = {}
for n in range(1, 21):
    cp = f"750{n:02d}"
    base = f"paris {n}"
    if n == 1:
        variants = [base, f"paris {n}er", f"paris {n}e", f"paris {n}ème"]
    else:
        variants = [base, f"paris {n}e", f"paris {n}ème"]
    for v in variants:
        PARIS_ARR_CP[v] = cp

PARIS_COMMUNE_INSEE = "75056"
PARIS_POSTCODES = [f"750{n:02d}" for n in range(1, 21)]  # 75001..75020

# --- Lyon ---
LYON_ARR_CP = {}
for n in range(1, 10):
    cp = f"690{n:02d}"
    base = f"lyon {n}"
    if n == 1:
        variants = [base, f"lyon {n}er", f"lyon {n}e", f"lyon {n}ème"]
    else:
        variants = [base, f"lyon {n}e", f"lyon {n}ème"]
    for v in variants:
        LYON_ARR_CP[v] = cp

LYON_COMMUNE_INSEE = "69123"
LYON_POSTCODES = [f"690{n:02d}" for n in range(1, 10)]  # 69001..69009
