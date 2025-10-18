# Changelog

Tous les changements notables de ce projet seront documentés dans ce fichier.

Le format est basé sur [Keep a Changelog](https://keepachangelog.com/fr/1.0.0/),
et ce projet adhère au [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2025-01-18

### Ajouté
- Serveur MCP initial avec FastMCP
- Intégration API France Travail Offres d'emploi v2
- Recherche d'offres avec filtres avancés
- Gestion géographique intelligente (villes, arrondissements)
- Extraction de profils CV (PDF, DOCX, TXT)
- Algorithmes de matching CV/offres
- Recherche d'offres similaires par code ROME
- Pipeline complet de recherche et classement
- Tests unitaires complets
- Documentation détaillée

### Fonctionnalités
- `search_offres` - Recherche d'offres avec filtres
- `get_offre_details` - Détails d'une offre spécifique
- `find_similar_jobs` - Offres similaires
- `extract_cv_profile` - Extraction de profil CV
- `score_cv_against_offers` - Matching CV/offres
- `find_and_rank_offres` - Pipeline complet

### Technique
- Architecture modulaire Python
- Authentification OAuth2 France Travail
- Gestion d'erreurs robuste
- Cache intelligent pour performances
- Support des environnements virtuels avec uv
- Configuration via variables d'environnement

## [0.0.1] - 2024-12-01

### Développement Initial
- Structure de base du serveur MCP
- Intégration API France Travail
- Premiers outils de recherche
- Configuration Gemini CLI
