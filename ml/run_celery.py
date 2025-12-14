"""
Script de démarrage pour Celery Worker.
"""
import os
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

if __name__ == "__main__":
    from celery import Celery
    from src.tasks.celery_app import celery_app
    
    # Démarrer le worker
    celery_app.worker_main([
        'worker',
        '--loglevel=info',
        '--concurrency=4'
    ])

