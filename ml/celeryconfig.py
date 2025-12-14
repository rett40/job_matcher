"""
Configuration Celery pour le projet Job Matcher.
"""
import os

# Broker et backend
broker_url = os.getenv('CELERY_BROKER_URL', 'amqp://guest:guest@localhost:5672//')
result_backend = os.getenv('CELERY_RESULT_BACKEND', 'rpc://')

# Sérialisation
task_serializer = 'json'
accept_content = ['json']
result_serializer = 'json'

# Timezone
timezone = 'UTC'
enable_utc = True

# Limites de temps
task_time_limit = 300  # 5 minutes
task_soft_time_limit = 240  # 4 minutes

# Workers
worker_prefetch_multiplier = 1
worker_max_tasks_per_child = 50

# Retry
task_acks_late = True
task_reject_on_worker_lost = True

# Routes (optionnel)
task_routes = {
    'src.tasks.cv_processing.process_cv_task': {'queue': 'cv_processing'},
    'src.tasks.cv_processing.process_batch_cvs_task': {'queue': 'cv_batch'},
}

