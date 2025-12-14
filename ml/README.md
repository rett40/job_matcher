# Job Matcher IA

Plateforme intelligente pour le matching automatique de candidats avec des offres d'emploi en analysant les CV (PDF) et les descriptions de poste grâce au NLP et au Machine Learning.

## 🚀 Fonctionnalités

- **Extraction automatique** des données depuis les CV (PDF)
- **Analyse NLP** des compétences, expérience et éducation
- **Scoring intelligent** avec pondération des compétences
- **Fuzzy matching** pour les compétences similaires
- **Traitement asynchrone** avec Celery pour les traitements en masse
- **API REST** complète avec FastAPI
- **Monitoring** avec Flower

## 📋 Prérequis

- Python 3.10+
- Docker et Docker Compose (optionnel)
- RabbitMQ (pour Celery)

## 🛠️ Installation

### Installation locale

1. Cloner le repository
```bash
cd smart-job-matcher/ml
```

2. Créer un environnement virtuel
```bash
python -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate
```

3. Installer les dépendances
```bash
pip install -r requirements.txt
```

4. Télécharger le modèle spaCy
```bash
python -m spacy download en_core_web_sm
```

5. Démarrer RabbitMQ (pour Celery)
```bash
# Avec Docker
docker run -d -p 5672:5672 -p 15672:15672 rabbitmq:3-management

# Ou installer RabbitMQ localement
```

### Installation avec Docker

```bash
docker-compose up -d
```

Cela démarre:
- L'API FastAPI sur http://localhost:8000
- RabbitMQ sur http://localhost:15672 (management UI)
- Celery Worker
- Flower (monitoring) sur http://localhost:5555

## 📖 Utilisation

### Démarrer l'API

```bash
uvicorn main:app --reload
```

L'API sera disponible sur http://localhost:8000

### Documentation API

Une fois l'API démarrée, accédez à:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Exemple d'utilisation

#### Analyse synchrone

```python
import requests

url = "http://localhost:8000/analyze"
data = {
    "cv_url": "path/to/cv.pdf",
    "job": {
        "description": "We are looking for a Python developer with 3+ years of experience...",
        "skills": ["python", "sql", "docker"],
        "min_experience": 3,
        "critical_skills": ["python"]
    }
}

response = requests.post(url, json=data)
result = response.json()
print(f"Match score: {result['match_score']}%")
```

#### Analyse asynchrone

```python
# Créer une tâche
response = requests.post("http://localhost:8000/analyze/async", json=data)
task_id = response.json()["task_id"]

# Vérifier le statut
status_response = requests.get(f"http://localhost:8000/tasks/{task_id}")
print(status_response.json())
```

### Démarrer Celery Worker

```bash
celery -A src.tasks.celery_app worker --loglevel=info
```

### Monitoring avec Flower

```bash
celery -A src.tasks.celery_app flower
```

Accédez à http://localhost:5555

## 🧪 Tests

```bash
# Exécuter tous les tests
pytest tests/

# Avec couverture
pytest tests/ --cov=src --cov-report=html
```

## 📁 Structure du projet

```
ml/
├── src/
│   ├── data_processing/    # Traitement PDF et nettoyage texte
│   ├── nlp/                # Modules NLP (parsing CV, job)
│   ├── matching/           # Algorithme de matching
│   ├── tasks/              # Tâches Celery
│   └── utils/              # Utilitaires (synonymes, pondération)
├── data/                   # Données de référence (skills, degrees)
├── tests/                  # Tests unitaires
├── notebooks/              # Notebooks Jupyter
├── main.py                 # API FastAPI principale
├── celeryconfig.py         # Configuration Celery
├── requirements.txt        # Dépendances Python
├── Dockerfile              # Image Docker
└── docker-compose.yml      # Configuration Docker Compose
```

## 🔧 Configuration

### Pondération des compétences

Vous pouvez définir des compétences critiques qui auront un poids plus élevé:

```python
{
    "job": {
        "critical_skills": ["python", "sql"]
    }
}
```

### Poids personnalisés

```python
{
    "match_weights": {
        "skills": 0.5,
        "experience": 0.3,
        "education": 0.2
    }
}
```

## 🚀 Déploiement

### Production

1. Configurer les variables d'environnement
2. Utiliser un broker de messages robuste (Redis recommandé)
3. Configurer plusieurs workers Celery
4. Utiliser un serveur WSGI (Gunicorn) au lieu de Uvicorn en développement

```bash
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker
```

## 📝 Améliorations futures

- [ ] Support multilingue (français, anglais)
- [ ] Matching contextuel avancé
- [ ] Recommandation de postes alternatifs
- [ ] Versioning des CV
- [ ] Export de rapports PDF/HTML
- [ ] Dashboard interactif
- [ ] Intégration avec bases de données externes

## 📄 Licence

MIT

## 👥 Contribution

Les contributions sont les bienvenues ! N'hésitez pas à ouvrir une issue ou une pull request.

