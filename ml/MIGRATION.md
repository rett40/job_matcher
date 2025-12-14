# Guide de Migration

## Ancienne structure → Nouvelle structure

### Changements principaux

1. **Structure modulaire**: Le code a été réorganisé dans `src/` avec des modules séparés
2. **API améliorée**: `main.py` remplace `api/main.py` avec des fonctionnalités étendues
3. **Traitement asynchrone**: Ajout de Celery pour les traitements en masse

### Anciens fichiers (à migrer)

#### `api/main.py` → `main.py`
L'ancien fichier API a été remplacé par une version complète dans `main.py` avec:
- Endpoints synchrones et asynchrones
- Upload de fichiers
- Gestion des tâches
- Documentation Swagger automatique

#### `nlp/` → `src/nlp/`
Les modules NLP ont été améliorés:
- `cv_parser.py`: Extraction plus complète (sections, expérience détaillée)
- `job_parser.py`: Extraction des exigences d'éducation et expérience
- `matcher.py`: Déplacé dans `src/matching/` avec scoring amélioré

### Nouveaux modules

- `src/data_processing/`: Traitement PDF et nettoyage texte
- `src/matching/`: Algorithme de matching amélioré
- `src/tasks/`: Tâches Celery pour traitement asynchrone
- `src/utils/`: Utilitaires (synonymes, pondération, chemins)

### Migration du code existant

#### Ancien code
```python
from nlp.cv_parser import parse_cv
from nlp.job_parser import extract_job_requirements
from nlp.matcher import compute_match
```

#### Nouveau code
```python
from src.nlp.cv_parser import parse_cv
from src.nlp.job_parser import extract_job_requirements
from src.matching.matcher import compute_match
```

### Utilisation de l'API

#### Ancien endpoint
```python
POST /analyze
{
    "cv_path": "path/to/cv.pdf",
    "job": {
        "description": "...",
        "skills": [...],
        "min_experience": 3
    }
}
```

#### Nouveaux endpoints
```python
# Synchrone (identique mais avec plus d'options)
POST /analyze
{
    "cv_url": "path/to/cv.pdf",
    "job": {
        "description": "...",
        "skills": [...],
        "min_experience": 3,
        "critical_skills": [...]  # Nouveau
    },
    "skill_weights": {...},  # Nouveau
    "match_weights": {...}    # Nouveau
}

# Asynchrone (nouveau)
POST /analyze/async
# Retourne task_id, utiliser GET /tasks/{task_id} pour les résultats

# Batch (nouveau)
POST /analyze/batch
{
    "cv_urls": [...],
    "job": {...}
}
```

### Actions recommandées

1. **Supprimer les anciens fichiers** (optionnel):
   - `api/main.py` (remplacé par `main.py`)
   - `nlp/` (remplacé par `src/nlp/`)

2. **Mettre à jour les imports** dans votre code

3. **Utiliser la nouvelle API** avec les fonctionnalités étendues

4. **Configurer Celery** pour le traitement asynchrone si nécessaire

