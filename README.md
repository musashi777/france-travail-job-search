# Serveur MCP France Travail - Assistant de Recherche d'Emploi

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![MCP Protocol](https://img.shields.io/badge/MCP-Protocol-green.svg)](https://spec.modelcontextprotocol.io/)

Un serveur MCP (Model Context Protocol) Python qui transforme Gemini CLI en assistant expert de recherche d'emploi via l'API France Travail.

## 🚀 Fonctionnalités Principales

### 🔍 Recherche Avancée d'Emploi
- **Recherche par mots-clés** avec filtres avancés
- **Localisation intelligente** (villes, arrondissements, codes postaux)
- **Filtrage par type de contrat**, **salaire**, et **temps de travail**
- **Tri des résultats** par date ou pertinence
- **Niveau d'expérience** et secteur d'activité

### 📊 Analyse et Matching
- **Extraction automatique de profils CV** (PDF, DOCX, TXT)
- **Scoring de matching** entre CV et offres d'emploi
- **Recherche d'offres similaires** basée sur le code ROME
- **Pipeline complet** de recherche et classement

### 🗺️ Gestion Géographique
- **Normalisation automatique** des noms de lieux
- **Support des arrondissements** (Paris 11e, Marseille 8e, etc.)
- **Recherche par rayon** avec coordonnées GPS
- **Mapping INSEE/Code Postal** intelligent

## 🛠 Architecture Technique

```
france-travail-job-search/
├── server.py              # Serveur MCP principal
├── ft_client.py           # Client API France Travail
├── auth.py               # Gestion d'authentification OAuth2
├── geo_service.py        # Service de géolocalisation
├── cv_parser.py          # Parser de CV
├── matching.py           # Algorithmes de matching
├── models.py             # Modèles de données Pydantic
├── config.py             # Configuration
├── logger.py             # Logging structuré
└── tests/                # Tests unitaires
```

## 📋 Prérequis

- **Python 3.10+** avec `uv` (recommandé)
- **Node.js 20+** pour Gemini CLI
- **Compte France Travail** avec accès API
- **Gemini CLI** installé et configuré

## ⚡ Installation Rapide

### 1. Cloner le dépôt
```bash
git clone https://github.com/votre-username/france-travail-job-search.git
cd france-travail-job-search
```

### 2. Configuration de l'environnement
```bash
# Créer l'environnement virtuel
uv venv
source .venv/bin/activate

# Installer les dépendances
uv pip install -e .
```

### 3. Configuration des identifiants
Créez un fichier `.env` :
```env
FT_CLIENT_ID="votre_client_id"
FT_CLIENT_SECRET="votre_client_secret"
```

### 4. Configuration Gemini CLI
Ajoutez dans `~/.gemini/settings.json` :
```json
{
  "mcp_servers": [
    {
      "command": "/chemin/vers/projet/.venv/bin/python",
      "args": ["/chemin/vers/projet/server.py"],
      "cwd": "/chemin/vers/projet",
      "name": "France Travail Job Search"
    }
  ]
}
```

## 🎯 Utilisation

### Avec Gemini CLI
```bash
gemini
```

**Exemples d'interactions :**
- "Recherche des offres de développeur Python à Paris en CDI"
- "Trouve des postes de commercial dans le 13e arrondissement de Marseille"
- "Analyse mon CV et trouve les offres qui correspondent le mieux"
- "Donne-moi les détails de l'offre ID-12345"

### Outils Disponibles

| Outil | Description |
|-------|-------------|
| `search_offres` | Recherche d'offres avec filtres |
| `get_offre_details` | Détails d'une offre spécifique |
| `find_similar_jobs` | Offres similaires à une référence |
| `extract_cv_profile` | Extraction de profil depuis un CV |
| `score_cv_against_offers` | Matching CV/offres |
| `find_and_rank_offres` | Pipeline complet de recherche |

## 🔧 Développement

### Structure des Tests
```bash
# Lancer tous les tests
pytest

# Tests spécifiques
pytest tests/test_server.py -v
pytest tests/test_ft_client.py -v
```

### Ajouter un Nouvel Outil
```python
@mcp.tool()
async def votre_outil(param1: str, param2: int) -> str:
    """Description de l'outil"""
    # Implémentation
    return resultat
```

## 📊 API France Travail

Ce projet utilise l'API **Offres d'emploi v2** de France Travail avec :
- **Authentification OAuth2** (Client Credentials)
- **Pagination automatique** des résultats
- **Gestion des erreurs** robuste
- **Cache intelligent** pour les performances

## 🤝 Contribution

Les contributions sont bienvenues ! Voici comment contribuer :

1. Fork le projet
2. Créer une branche feature (`git checkout -b feature/AmazingFeature`)
3. Commit les changements (`git commit -m 'Add AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request

### Standards de Code
- Respecter PEP 8
- Ajouter des tests pour les nouvelles fonctionnalités
- Documenter les nouvelles APIs
- Mettre à jour le CHANGELOG

## 📝 Licence

Distribué sous licence MIT. Voir `LICENSE` pour plus d'informations.

## 🙏 Remerciements

- **France Travail** pour l'accès à l'API Offres d'emploi
- **Google** pour Gemini CLI et le protocole MCP
- **FastMCP** pour le framework de serveur MCP
- **La communauté open source** pour les librairies utilisées

---

**Développé avec ❤️ pour aider les chercheurs d'emploi en France**
