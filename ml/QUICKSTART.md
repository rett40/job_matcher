# Guide de Démarrage Rapide

## Installation rapide

### 1. Avec Docker (recommandé)

```bash
cd smart-job-matcher/ml
docker-compose up -d
```

L'API sera disponible sur http://localhost:8000

### 2. Installation manuelle

```bash
cd smart-job-matcher/ml

# Créer l'environnement virtuel
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Installer les dépendances
pip install -r requirements.txt

# Télécharger le modèle spaCy
python -m spacy download en_core_web_sm

# Démarrer RabbitMQ (optionnel, pour Celery)
docker run -d -p 5672:5672 rabbitmq:3-management

# Démarrer l'API
python run.py
# ou
uvicorn main:app --reload
```

## Test rapide

### Avec curl

```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "cv_url": "path/to/your/cv.pdf",
    "job": {
      "description": "We are looking for a Python developer with experience in web development.",
      "skills": ["python", "javascript", "sql"],
      "min_experience": 2
    }
  }'
```

### Avec Python

```python
import requests

response = requests.post(
    "http://localhost:8000/analyze",
    json={
        "cv_url": "path/to/cv.pdf",
        "job": {
            "description": "Python developer needed",
            "skills": ["python", "sql"],
            "min_experience": 2
        }
    }
)

result = response.json()
print(f"Match Score: {result['match_score']}%")
print(f"Matched Skills: {result['matched_skills']}")
print(f"Missing Skills: {result['missing_skills']}")
```

## Endpoints principaux

- `GET /` - Page d'accueil
- `GET /health` - Vérification de santé
- `GET /docs` - Documentation Swagger
- `POST /analyze` - Analyse synchrone
- `POST /analyze/async` - Analyse asynchrone
- `GET /tasks/{task_id}` - Statut d'une tâche
- `POST /upload-cv` - Upload d'un CV

## Démarrer Celery Worker

```bash
# Dans un terminal séparé
celery -A src.tasks.celery_app worker --loglevel=info
```

## Monitoring avec Flower

```bash
celery -A src.tasks.celery_app flower
```

Accédez à http://localhost:5555

## Exécuter les tests

```bash
pytest tests/
```

## Structure des réponses

### Réponse d'analyse

```json
{
  "match_score": 85.5,
  "matched_skills": ["python", "sql"],
  "missing_skills": ["docker"],
  "cv_skills": ["python", "javascript", "sql", "react"],
  "total_experience_years": 5,
  "education_match": {
    "match": true,
    "score": 1.0,
    "details": "Diplôme requis trouvé"
  },
  "experience_match": {
    "match": true,
    "score": 1.0,
    "details": "Expérience suffisante (5 ans)"
  },
  "analysis": {
    "skills_score": 80.0,
    "experience_score": 100.0,
    "education_score": 100.0,
    "strengths": ["Excellent match des compétences", "Expérience suffisante"],
    "weaknesses": [],
    "recommendations": []
  }
}
```

## Problèmes courants

### Erreur: "Model 'en_core_web_sm' not found"
```bash
python -m spacy download en_core_web_sm
```

### Erreur: "Cannot connect to RabbitMQ"
- Vérifiez que RabbitMQ est démarré
- Vérifiez la variable d'environnement `CELERY_BROKER_URL`

### Erreur: "Cannot extract text from PDF"
- Vérifiez que le chemin du PDF est correct
- Essayez avec un autre PDF (certains PDFs scannés peuvent ne pas fonctionner)

## Prochaines étapes

1. Lire `README.md` pour plus de détails
2. Consulter `ARCHITECTURE.md` pour comprendre la structure
3. Voir `MIGRATION.md` si vous migrez depuis l'ancienne version

