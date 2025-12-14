# Architecture du Projet Job Matcher IA

## Vue d'ensemble

Le projet est organisé en modules modulaires et extensibles pour faciliter la maintenance et l'évolution.

## Structure des modules

### 1. `src/data_processing/`
**Responsabilité**: Traitement des fichiers PDF et nettoyage du texte

- `pdf_reader.py`: Extraction de texte depuis les PDF (pdfplumber, PyPDF2)
- `text_cleaner.py`: Nettoyage et normalisation du texte, extraction de sections

### 2. `src/nlp/`
**Responsabilité**: Analyse NLP des CV et descriptions de poste

- `nlp_loader.py`: Chargement et gestion du modèle spaCy
- `cv_parser.py`: Extraction des compétences, éducation, expérience depuis un CV
- `job_parser.py`: Extraction des exigences depuis une description de poste

### 3. `src/matching/`
**Responsabilité**: Algorithme de matching et scoring

- `matcher.py`: 
  - Matching des compétences (exact et fuzzy)
  - Matching de l'éducation
  - Matching de l'expérience
  - Calcul du score global avec pondération

### 4. `src/tasks/`
**Responsabilité**: Traitement asynchrone avec Celery

- `celery_app.py`: Configuration Celery
- `cv_processing.py`: Tâches asynchrones pour le traitement des CV

### 5. `src/utils/`
**Responsabilité**: Utilitaires partagés

- `synonyms.py`: Gestion des synonymes et fuzzy matching
- `weighting.py`: Système de pondération des compétences
- `paths.py`: Gestion des chemins de fichiers

## Flux de données

### Traitement synchrone
```
CV (PDF) → pdf_reader → text_cleaner → cv_parser → matcher → Score
                                                              ↑
Description poste → job_parser ──────────────────────────────┘
```

### Traitement asynchrone
```
API → Celery Task → Worker → Traitement → Résultat stocké
                              ↓
                         RabbitMQ (broker)
```

## Configuration

### Variables d'environnement
- `CELERY_BROKER_URL`: URL du broker RabbitMQ
- `CELERY_RESULT_BACKEND`: Backend pour les résultats
- `API_HOST`: Host de l'API (défaut: 0.0.0.0)
- `API_PORT`: Port de l'API (défaut: 8000)

### Fichiers de données
- `data/hard_skills.json`: Liste des compétences techniques
- `data/soft_skills.json`: Liste des compétences comportementales
- `data/degrees.json`: Liste des diplômes
- `data/skill_synonyms.json`: Dictionnaire de synonymes

## Scoring

Le score global est calculé avec la formule:
```
match_score = 0.5 * skill_score + 0.3 * experience_score + 0.2 * education_score
```

Les poids peuvent être personnalisés via l'API.

## Extensibilité

### Ajouter une nouvelle compétence
1. Ajouter dans `data/hard_skills.json` ou `data/soft_skills.json`
2. Optionnel: Ajouter des synonymes dans `data/skill_synonyms.json`

### Ajouter un nouveau critère de matching
1. Créer une fonction dans `src/matching/matcher.py`
2. Intégrer dans `compute_match()`
3. Mettre à jour les poids dans la configuration

### Ajouter un nouveau format de CV
1. Étendre `src/data_processing/pdf_reader.py`
2. Adapter `src/nlp/cv_parser.py` si nécessaire

## Performance

- **Traitement synchrone**: ~2-5 secondes par CV
- **Traitement asynchrone**: Dépend du nombre de workers
- **Scalabilité**: Horizontal avec plusieurs workers Celery

## Sécurité

- Validation des entrées avec Pydantic
- Gestion des erreurs et retry automatique
- Limites de temps pour les tâches (5 min max)

