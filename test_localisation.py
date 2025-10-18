import json
from server import search_offres, debug_last_request

def test_recherche_par_ville():
    print("\n=== Test 1: Recherche par nom de ville ===")
    try:
        resultats = search_offres(
            query="informatique",
            filters={"lieu": "Paris"},
            per_page=3,
            view="raw"
        )
        
        if resultats is None:
            print("ERREUR: La réponse de l'API est None")
            return None
            
        print(f"Statut de la réponse: {resultats.get('status_code', 'Inconnu')}")
        print(f"Message: {resultats.get('message', 'Aucun message')}")
        
        if 'items' in resultats:
            print(f"Nombre de résultats: {len(resultats['items'])}")
            if resultats['items']:
                print("\nPremière offre:")
                premiere_offre = resultats['items'][0]
                print(f"  - Titre: {premiere_offre.get('intitule')}")
                print(f"  - Entreprise: {premiere_offre.get('entreprise', {}).get('nom')}")
                print(f"  - Lieu: {premiere_offre.get('lieuTravail', {}).get('libelle')}")
        else:
            print("Aucun résultat trouvé ou clé 'items' manquante dans la réponse")
            print(f"Réponse complète: {json.dumps(resultats, indent=2, ensure_ascii=False)}")
        
        # Afficher la dernière requête pour le débogage
        debug = debug_last_request()
        print("\nDernière requête API:")
        print(f"URL: {debug.get('url')}")
        print(f"Paramètres: {debug.get('request_params')}")
        
        return resultats
        
    except Exception as e:
        print(f"ERREUR lors de la recherche par ville: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def test_recherche_par_code_postal():
    print("\n=== Test 2: Recherche par code postal ===")
    try:
        resultats = search_offres(
            query="développeur",
            filters={"codePostal": "75001"},
            per_page=2,
            view="raw"
        )
        
        if resultats is None:
            print("ERREUR: La réponse de l'API est None")
            return None
            
        print(f"Statut de la réponse: {resultats.get('status_code', 'Inconnu')}")
        print(f"Message: {resultats.get('message', 'Aucun message')}")
        
        if 'items' in resultats:
            print(f"Nombre de résultats: {len(resultats['items'])}")
            if resultats['items']:
                print("\nPremière offre:")
                premiere_offre = resultats['items'][0]
                print(f"  - Titre: {premiere_offre.get('intitule')}")
                print(f"  - Entreprise: {premiere_offre.get('entreprise', {}).get('nom')}")
                print(f"  - Lieu: {premiere_offre.get('lieuTravail', {}).get('libelle')}")
        else:
            print("Aucun résultat trouvé ou clé 'items' manquante dans la réponse")
            print(f"Réponse complète: {json.dumps(resultats, indent=2, ensure_ascii=False)[:500]}...")  # Limiter la sortie
        
        # Afficher la dernière requête pour le débogage
        debug = debug_last_request()
        print("\nDernière requête API:")
        print(f"URL: {debug.get('url')}")
        print(f"Paramètres: {debug.get('request_params')}")
        
        return resultats
        
    except Exception as e:
        print(f"ERREUR lors de la recherche par code postal: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def test_recherche_avec_distance():
    print("\n=== Test 3: Recherche avec distance ===")
    try:
        resultats = search_offres(
            query="technicien",
            filters={
                "lieu": "Lyon",
            },
            distance=10,  # 10km
            per_page=2,
            view="raw"
        )
        
        print(f"Nombre de résultats: {len(resultats.get('items', []))}")
        if resultats.get('items'):
            for i, offre in enumerate(resultats['items'], 1):
                print(f"\nOffre {i}:")
                print(f"  - Titre: {offre.get('intitule')}")
                print(f"  - Entreprise: {offre.get('entreprise', {}).get('nom')}")
                print(f"  - Lieu: {offre.get('lieuTravail', {}).get('libelle')}")
                print(f"  - Distance: {offre.get('distance')} km" if offre.get('distance') else "  - Distance: Non spécifiée")
        
        return resultats
    except Exception as e:
        print(f"Erreur lors de la recherche avec distance: {e}")
        return None

if __name__ == "__main__":
    print("=== Début des tests de localisation ===")
    
    # Test 1: Recherche par nom de ville
    test_recherche_par_ville()
    
    # Test 2: Recherche par code postal
    test_recherche_par_code_postal()
    
    # Test 3: Recherche avec distance
    test_recherche_avec_distance()
    
    print("\n=== Fin des tests ===")
