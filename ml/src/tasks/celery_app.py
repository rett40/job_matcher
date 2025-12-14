"""
Configuration et initialisation de Celery pour le traitement asynchrone.
Compatible Windows + Redis.
"""
from celery import Celery
import os

# =============================
# Configuration Redis (par défaut)
# =============================
broker_url = os.getenv(
    "CELERY_BROKER_URL",
    "redis://localhost:6379/0"
)

result_backend = os.getenv(
    "CELERY_RESULT_BACKEND",
    "redis://localhost:6379/0"
)

# =============================
# Instance Celery
# =============================
celery_app = Celery(
    "job_matcher",
    broker=broker_url,
    backend=result_backend,
    include=["src.tasks.cv_processing"]
)

# =============================
# Configuration Celery
# =============================
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,

    # Windows-safe
    worker_pool="solo",

    # Monitoring & stabilité
    task_track_started=True,
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=50,
)
