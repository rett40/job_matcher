"""
Tâches Celery pour le traitement asynchrone des CV.
"""
import logging
from typing import Dict, Optional
from .celery_app import celery_app
from ..data_processing.pdf_reader import extract_text_from_pdf_url
from ..nlp.cv_parser import parse_cv
from ..nlp.job_parser import extract_job_requirements
from ..matching.matcher import compute_match

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def process_cv_task(self, cv_url: str, job_description: str, 
                   job_skills: Optional[list] = None,
                   min_experience: Optional[int] = None,
                   skill_weights: Optional[dict] = None) -> Dict:
    """
    Tâche asynchrone pour traiter un CV et calculer le score de matching.
    
    Args:
        cv_url: URL ou chemin vers le CV (PDF)
        job_description: Description complète de l'offre d'emploi
        job_skills: Compétences requises (optionnel)
        min_experience: Expérience minimum requise (optionnel)
        skill_weights: Pondération des compétences (optionnel)
    
    Returns:
        Dictionnaire avec les résultats du matching
    """
    try:
        logger.info(f"Traitement du CV: {cv_url}")
        
        # Étape 1: Extraire le texte du PDF
        cv_text = extract_text_from_pdf_url(cv_url)
        if not cv_text:
            raise ValueError(f"Impossible d'extraire le texte du CV: {cv_url}")
        
        # Étape 2: Parser le CV
        cv_data = parse_cv(cv_text)
        
        # Étape 3: Extraire les exigences du poste
        job_requirements = extract_job_requirements(
            job_description,
            skills_from_db=job_skills,
            min_experience=min_experience
        )
        
        # Étape 4: Calculer le matching
        result = compute_match(cv_data, job_requirements, weights=skill_weights)
        
        # Ajouter les données du CV au résultat
        result['cv_data'] = cv_data
        result['job_requirements'] = job_requirements
        
        logger.info(f"CV traité avec succès. Score: {result['match_score']}%")
        
        return result
        
    except Exception as exc:
        logger.error(f"Erreur lors du traitement du CV {cv_url}: {str(exc)}")
        
        # Retry automatique
        raise self.retry(exc=exc)


@celery_app.task(bind=True, max_retries=3)
def process_batch_cvs_task(self, cv_urls: list, job_description: str,
                           job_skills: Optional[list] = None,
                           min_experience: Optional[int] = None) -> Dict:
    """
    Tâche pour traiter plusieurs CV en batch.
    
    Args:
        cv_urls: Liste des URLs/chemins des CV
        job_description: Description de l'offre
        job_skills: Compétences requises
        min_experience: Expérience minimum
    
    Returns:
        Dictionnaire avec les résultats pour chaque CV
    """
    results = {}
    
    for cv_url in cv_urls:
        try:
            # Traiter chaque CV individuellement
            result = process_cv_task.delay(
                cv_url, job_description, job_skills, min_experience
            )
            results[cv_url] = {
                'task_id': result.id,
                'status': 'pending'
            }
        except Exception as e:
            logger.error(f"Erreur lors de l'envoi de la tâche pour {cv_url}: {str(e)}")
            results[cv_url] = {
                'status': 'error',
                'error': str(e)
            }
    
    return results

