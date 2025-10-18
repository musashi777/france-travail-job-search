# Audit du Projet FTCLI

Ce document résume l'analyse du projet `gemini-mcp-search-emploi`. L'audit a été réalisé en se basant sur l'inspection du code source et des fichiers de configuration fournis.

## 1. Architecture

Le projet est un serveur MCP (Model Context Protocol) conçu pour s'interfacer avec Gemini CLI. Il expose les fonctionnalités de l'API France Travail comme des outils utilisables par le modèle de langage.

L'architecture est modulaire et bien structurée pour un projet de cette taille :
- **Point d'entrée** : `server.py` utilise `FastMCP` pour définir et exposer les outils à Gemini CLI.
- **Client API** : `ft_client.py` est un client robuste pour l'API France Travail. Il gère l'authentification, la construction des requêtes, le parsing des réponses et la gestion des erreurs.
- **Authentification** : `auth.py` gère le cycle de vie du token OAuth2 (obtention et mise en cache en mémoire), ce qui est efficace pour ce cas d'usage.
- **Services de support** :
    - `http_session.py` : Met en place une session `requests` avec une politique de *retry*, ce qui fiabilise les appels réseau.
    - `geo_service.py` : Service intelligent qui traduit les requêtes de localisation en langage naturel (ex: "Paris 11e") en codes géographiques exploitables par l'API, en utilisant une API externe (`api-adresse.data.gouv.fr`).
    - `storage_service.py` : Assure la persistance des recherches sauvegardées dans un fichier JSON (`searches.json`), rendant l'outil plus pratique pour l'utilisateur.
    - `cache_service.py` : Fournit un cache en mémoire simple pour les résultats de recherche, afin de réduire la latence et le nombre d'appels API.
- **Modèles de données** : `models.py` utilise Pydantic pour valider et structurer les données (filtres de recherche, réponses API), ce qui renforce la robustesse du code.
- **Configuration** : `config.py` centralise les constantes et `python-dotenv` est utilisé pour gérer les secrets, ce qui est une bonne pratique.

Le flux de données est clair : Gemini CLI appelle un outil -> `server.py` traite la requête -> `ft_client.py` interroge l'API France Travail -> la réponse est retournée à Gemini.

## 2. Qualité du Code et Risques

La qualité globale du code est bonne, avec des pratiques modernes de développement Python.

**Points forts**:
- **Lisibilité** : Le code est clair, bien commenté et suit les conventions PEP 8.
- **Gestion des erreurs** : La gestion des erreurs réseau et des erreurs de validation de l'API est robuste, notamment dans `ft_client.py` qui inspecte les réponses d'erreur JSON.
- **Dépendances** : L'utilisation de `pyproject.toml` et `uv` est moderne et efficace. Les dépendances sont versionnées.

**Dette technique et risques identifiés**:
- **Code mort** : Le fichier `client.py` semble être une version plus ancienne et non utilisée de `ft_client.py`. Sa présence peut prêter à confusion.
- **Gestion des filtres complexe** : Dans `server.py`, la fonction `search_offres` contient une logique de "post-filtrage" pour la localisation. Bien que ce soit une solution de contournement intelligente si l'API est limitée, elle ajoute de la complexité et peut être fragile (ex: `startswith("13 - ")`).
- **Exception trop large** : Dans `geo_service.py`, un `except Exception` est utilisé. Cela empêche le plantage mais peut masquer la nature réelle d'une erreur sous-jacente.
- **Cache simpliste** : Le `cache_service.py` est `thread-unsafe`. C'est acceptable pour un serveur MCP basé sur STDIO, comme mentionné dans le code, mais constitue une limitation si l'architecture du serveur évoluait.

## 3. Tests

La stratégie de test est un point fort majeur du projet.
- **Couverture** : Des tests significatifs existent pour presque tous les modules : `auth`, `ft_client`, `geo_service`, `models`, `server`, et `storage_service`.
- **Qualité des tests** : Les tests sont bien écrits et utilisent des `mocks` et des `fixtures` (`requests-mock`, `pytest-mock`) pour isoler les composants, en particulier les services externes.
- **Cas testés** : Les tests couvrent les cas nominaux, les cas d'erreur (API renvoyant 4xx/5xx) et les cas limites (données manquantes dans les réponses), ce qui garantit une bonne fiabilité.

## 4. Sécurité

Les aspects sécurité sont bien gérés.
- **Gestion des secrets** : L'utilisation de `.env` pour les clés d'API est une pratique standard et sécurisée. Le fichier `.env.example` guide correctement l'utilisateur.
- **Authentification** : Le flux OAuth2 est correctement implémenté. Le cache du token en mémoire est sécurisé dans le contexte d'un processus unique.
- **Fiabilité des appels** : La politique de *retry* configurée dans `http_session.py` protège contre les défaillances réseau temporaires et le *rate limiting* simple.

## 5. Expérience Développeur (DX) et Déploiement

L'expérience développeur est excellente.
- **Documentation** : Le `README.md` est exemplaire. Il est complet, clair et guide l'utilisateur à travers l'installation, la configuration (y compris pour Gemini CLI) et l'utilisation avec des exemples concrets.
- **Installation** : Les instructions sont claires et promeuvent l'utilisation d'outils modernes (`uv`).
- **Configuration** : La séparation de la configuration et des secrets est bien faite.
- **Scripts** : Un point d'entrée est défini dans `pyproject.toml`, ce qui facilite le lancement.

## 6. Recommandations

### Quick Wins (Gains rapides)
1.  **Supprimer le code mort** : Supprimer le fichier `client.py` pour éviter toute confusion.
2.  **Améliorer le logging dans `geo_service.py`** : Remplacer `except Exception:` par un logging de l'exception spécifique pour faciliter le débogage :
    ```python
    except requests.RequestException as e:
        log.error(f"Erreur API Géo: {e}")
        return None
    ```
3.  **Ignorer les fichiers générés** : S'assurer que le fichier `searches.json` et les logs (`server.log`) sont bien présents dans le `.gitignore`.

### Améliorations
1.  **Utiliser des exceptions custom** : Dans `ft_client.py`, remplacer `raise RuntimeError(...)` par des classes d'exception personnalisées (ex: `FranceTravailAPIError(RuntimeError)`) pour permettre une capture d'erreur plus fine par les appelants.
2.  **Clarifier la logique de filtrage** : Revoir les commentaires et la logique dans `server.py:search_offres`. Si le post-filtrage est nécessaire, documenter clairement *pourquoi* (limitation de l'API) dans un commentaire de bloc.
3.  **Documenter le cache** : Ajouter une note dans le `README.md` ou en commentaire de `cache_service.py` sur ses limitations (en mémoire, non-thread-safe) et le cas d'usage prévu.