from server import search_offres
import json

# Recherche d'offres d'emploi en informatique à Paris
resultats = search_offres(
    query="informatique",
    filters={"lieu": "Paris"},
    page=1,
    per_page=3,
    view="raw"  # Utiliser la vue raw pour avoir tous les détails
)

# Afficher les résultats au format JSON pour voir la structure complète
with open('resultats_recherche.json', 'w', encoding='utf-8') as f:
    json.dump(resultats, f, ensure_ascii=False, indent=2)

print("Résultats de la recherche enregistrés dans 'resultats_recherche.json'")
print(f"Nombre total d'offres trouvées: {resultats.get('pagination', {}).get('total', 0)}")

# Afficher un aperçu des offres
offres = resultats.get('items', [])
for i, offre in enumerate(offres[:3], 1):  # Limiter à 3 offres pour l'affichage
    print(f"\n--- Offre {i} ---")
    print(f"ID: {offre.get('id')}")
    print(f"Titre: {offre.get('intitule')}")
    print(f"Entreprise: {offre.get('entreprise', {}).get('nom', 'Non spécifié')}")
    print(f"Lieu: {offre.get('lieuTravail', {}).get('libelle', 'Non spécifié')}")
    print(f"Type de contrat: {offre.get('typeContratLibelle', 'Non spécifié')}")
    
    # Afficher la description en limitant la longueur
    description = offre.get('description', 'Aucune description')
    if len(description) > 200:
        description = description[:200] + '...'
    print(f"Description: {description}")
    
    # Afficher l'URL de l'offre
    url_origine = offre.get('origineOffre', {}).get('urlOrigine', 'Non disponible')
    print(f"URL: {url_origine}")
