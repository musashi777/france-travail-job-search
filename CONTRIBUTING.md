# Guide de Contribution

Merci de votre intérêt pour contribuer à ce projet ! Ce guide vous aidera à participer efficacement.

## 🎯 Comment Contribuer

### Signaler un Bug
1. Vérifiez que le bug n'a pas déjà été signalé
2. Créez une issue avec un titre clair et descriptif
3. Incluez les étapes pour reproduire le bug
4. Ajoutez les logs d'erreur si disponibles
5. Spécifiez votre environnement (OS, Python version, etc.)

### Proposer une Amélioration
1. Vérifiez qu'une issue similaire n'existe pas
2. Ouvrez une issue décrivant l'amélioration proposée
3. Expliquez le bénéfice pour les utilisateurs
4. Si possible, proposez une implémentation

### Soumettre du Code
1. Forkez le dépôt
2. Créez une branche feature : `git checkout -b feature/nouvelle-fonctionnalite`
3. Committez vos changements : `git commit -m 'feat: ajout nouvelle fonctionnalité'`
4. Pushez la branche : `git push origin feature/nouvelle-fonctionnalite`
5. Ouvrez une Pull Request

## 🏗️ Structure du Projet

```
france-travail-job-search/
├── server.py              # Serveur MCP principal
├── ft_client.py           # Client API France Travail
├── auth.py               # Authentification OAuth2
├── geo_service.py        # Service géographique
├── cv_parser.py          # Parser de CV
├── matching.py           # Algorithmes de matching
├── models.py             # Modèles de données
├── config.py             # Configuration
├── tests/                # Tests unitaires
└── docs/                 # Documentation
```

## 🧪 Tests

### Exécuter les Tests
```bash
# Tous les tests
pytest

# Tests avec couverture
pytest --cov=.

# Tests spécifiques
pytest tests/test_server.py -v
```

### Écrire de Nouveaux Tests
- Un test par fonctionnalité
- Tests d'intégration pour les APIs externes
- Mock des appels API France Travail
- Tests de performance pour les algorithmes

## 📝 Standards de Code

### Python
- Respecter PEP 8
- Utiliser des docstrings Google style
- Type hints pour toutes les fonctions
- Noms de variables explicites

### Exemple de Fonction
```python
def search_offres(query: str, filters: Optional[Dict] = None) -> List[Offre]:
    """Recherche des offres d'emploi avec filtres.

    Args:
        query: Mots-clés de recherche
        filters: Filtres optionnels (lieu, type de contrat, etc.)

    Returns:
        Liste d'offres d'emploi correspondantes

    Raises:
        APIError: Si l'API France Travail retourne une erreur
    """
    # Implémentation
```

### Git
- Messages de commit conventionnels
- Une fonctionnalité par commit
- Pas de code commenté inutile

## 🔧 Développement Local

### Configuration
1. Fork et clone du dépôt
2. Créer un environnement virtuel : `uv venv`
3. Activer l'environnement : `source .venv/bin/activate`
4. Installer en mode développement : `uv pip install -e .`

### Variables d'Environnement
Créez un fichier `.env` :
```env
FT_CLIENT_ID="votre_client_id_de_test"
FT_CLIENT_SECRET="votre_secret_de_test"
```

### Test avec Gemini CLI
1. Configurer Gemini CLI avec le serveur local
2. Tester les interactions
3. Vérifier les logs

## 🚀 Processus de Review

### Avant de Soumettre
- [ ] Les tests passent
- [ ] La documentation est mise à jour
- [ ] Le code respecte les standards
- [ ] Les nouvelles fonctionnalités sont testées
- [ ] Aucune information sensible n'est commitée

### Pendant la Review
- Répondez aux commentaires rapidement
- Effectuez les modifications demandées
- Testez à nouveau après les modifications

## 📚 Documentation

### Mettre à Jour la Documentation
- README.md pour les fonctionnalités principales
- Docstrings pour le code
- CHANGELOG.md pour les nouvelles versions
- Exemples d'utilisation

### Ajouter un Nouvel Outil MCP
1. Ajouter la fonction dans `server.py`
2. Décorer avec `@mcp.tool()`
3. Documenter les paramètres et retour
4. Ajouter des tests
5. Mettre à jour le README

## 🐛 Débogage

### Problèmes Courants
- Erreurs d'authentification API
- Problèmes de géolocalisation
- Échecs de parsing de CV
- Timeouts API

### Logs
- Utiliser le logger configuré
- Niveaux de log appropriés
- Informations contextuelles

## 🤝 Code de Conduite

- Respect mutuel des contributeurs
- Communication constructive
- Accueil des nouvelles contributions
- Focus sur l'objectif du projet

## ❓ Questions ?

- Ouvrez une issue pour les questions techniques
- Utilisez les discussions GitHub pour les idées
- Contactez les mainteneurs pour les questions urgentes

Merci pour votre contribution ! 🎉
