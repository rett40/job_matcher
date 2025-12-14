"""
API principale FastAPI pour le Job Matcher IA.
"""
from fastapi import FastAPI, HTTPException, UploadFile, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
import os
import logging
from datetime import datetime

from src.data_processing.pdf_reader import extract_text_from_pdf_url
from src.nlp.cv_parser import parse_cv
from src.nlp.job_parser import extract_job_requirements
from src.matching.matcher import compute_match
from src.utils.weighting import SkillWeighting, create_critical_skills_weighting
from src.tasks.cv_processing import process_cv_task, process_batch_cvs_task

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Créer l'application FastAPI
app = FastAPI(
    title="Job Matcher IA API",
    description="API pour le matching intelligent de candidats avec des offres d'emploi",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # À restreindre en production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Modèles Pydantic
class JobRequirement(BaseModel):
    description: str = Field(..., description="Description complète de l'offre d'emploi")
    skills: Optional[List[str]] = Field(default=[], description="Compétences requises")
    min_experience: Optional[int] = Field(default=0, description="Expérience minimum requise (années)")
    critical_skills: Optional[List[str]] = Field(default=[], description="Compétences critiques (pondération plus élevée)")


class MatchRequest(BaseModel):
    cv_url: str = Field(..., description="URL ou chemin vers le CV (PDF)")
    job: JobRequirement
    skill_weights: Optional[Dict[str, float]] = Field(default=None, description="Pondération personnalisée des compétences")
    match_weights: Optional[Dict[str, float]] = Field(default=None, description="Poids pour skills/experience/education")


class MatchResponse(BaseModel):
    match_score: float = Field(..., description="Score de compatibilité global (0-100%)")
    matched_skills: List[str] = Field(..., description="Compétences matchées")
    missing_skills: List[str] = Field(..., description="Compétences manquantes")
    cv_skills: List[str] = Field(..., description="Toutes les compétences du CV")
    total_experience_years: int = Field(..., description="Expérience totale du candidat")
    education_match: Dict = Field(..., description="Résultat du matching éducation")
    experience_match: Dict = Field(..., description="Résultat du matching expérience")
    analysis: Dict = Field(..., description="Analyse détaillée (forces, faiblesses, recommandations)")
    cv_data: Optional[Dict] = Field(default=None, description="Données extraites du CV")
    job_requirements: Optional[Dict] = Field(default=None, description="Exigences extraites du poste")


class AsyncTaskResponse(BaseModel):
    task_id: str = Field(..., description="ID de la tâche Celery")
    status: str = Field(..., description="Status de la tâche")
    message: str = Field(..., description="Message informatif")


class BatchMatchRequest(BaseModel):
    cv_urls: List[str] = Field(..., description="Liste des URLs/chemins des CV")
    job: JobRequirement


# Endpoints
@app.get("/")
async def root():
    """Endpoint de santé."""
    return {
        "message": "Job Matcher IA API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Vérification de santé de l'API."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }


@app.post("/analyze", response_model=MatchResponse)
async def analyze_cv_sync(request: MatchRequest):
    """
    Analyse synchrone d'un CV avec une offre d'emploi.
    
    Cette méthode traite le CV immédiatement et retourne les résultats.
    Pour les traitements en masse, utilisez /analyze/async.
    """
    try:
        # Validation des entrées
        from src.utils.validators import (
            validate_cv_url, validate_job_description, 
            validate_skills, validate_experience, sanitize_text
        )
        
        if not validate_cv_url(request.cv_url):
            raise HTTPException(status_code=400, detail="URL ou chemin de CV invalide")
        
        if not validate_job_description(request.job.description):
            raise HTTPException(status_code=400, detail="Description de poste invalide ou trop courte")
        
        if not validate_skills(request.job.skills):
            raise HTTPException(status_code=400, detail="Liste de compétences invalide")
        
        if not validate_experience(request.job.min_experience):
            raise HTTPException(status_code=400, detail="Expérience minimum invalide")
        
        logger.info(f"Analyse synchrone du CV: {request.cv_url}")
        
        # Extraire le texte du PDF
        cv_text = extract_text_from_pdf_url(request.cv_url)
        if not cv_text:
            raise HTTPException(status_code=400, detail=f"Impossible d'extraire le texte du CV: {request.cv_url}")
        
        # Nettoyer le texte
        cv_text = sanitize_text(cv_text)
        
        # Parser le CV
        cv_data = parse_cv(cv_text)
        
        # Extraire les exigences du poste
        job_requirements = extract_job_requirements(
            request.job.description,
            skills_from_db=request.job.skills,
            min_experience=request.job.min_experience
        )
        
        # Créer le système de pondération si des compétences critiques sont spécifiées
        skill_weighting = None
        if request.job.critical_skills:
            skill_weighting = create_critical_skills_weighting(
                request.job.critical_skills,
                critical_weight=2.0
            )
        elif request.skill_weights:
            skill_weighting = SkillWeighting()
            skill_weighting.set_weights(request.skill_weights)
        
        # Calculer le matching
        result = compute_match(
            cv_data,
            job_requirements,
            skill_weighting=skill_weighting,
            weights=request.match_weights
        )
        
        # Ajouter les données complètes
        result['cv_data'] = cv_data
        result['job_requirements'] = job_requirements
        
        return MatchResponse(**result)
        
    except Exception as e:
        logger.error(f"Erreur lors de l'analyse: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Erreur lors de l'analyse: {str(e)}")


@app.post("/analyze/async", response_model=AsyncTaskResponse)
async def analyze_cv_async(request: MatchRequest):
    """
    Analyse asynchrone d'un CV avec une offre d'emploi.
    
    Retourne un task_id pour suivre le traitement.
    Utilisez /tasks/{task_id} pour récupérer les résultats.
    """
    try:
        logger.info(f"Analyse asynchrone du CV: {request.cv_url}")
        
        # Créer le système de pondération
        skill_weights = None
        if request.skill_weights:
            skill_weights = request.skill_weights
        elif request.job.critical_skills:
            # Créer des poids pour les compétences critiques
            skill_weights = {skill: 2.0 for skill in request.job.critical_skills}
        
        # Lancer la tâche Celery
        task = process_cv_task.delay(
            cv_url=request.cv_url,
            job_description=request.job.description,
            job_skills=request.job.skills,
            min_experience=request.job.min_experience,
            skill_weights=skill_weights
        )
        
        return AsyncTaskResponse(
            task_id=task.id,
            status="pending",
            message="Tâche de traitement créée avec succès"
        )
        
    except Exception as e:
        logger.error(f"Erreur lors de la création de la tâche: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Erreur: {str(e)}")


@app.post("/analyze/batch", response_model=AsyncTaskResponse)
async def analyze_batch_cvs(request: BatchMatchRequest):
    """
    Analyse asynchrone de plusieurs CV en batch.
    
    Traite plusieurs CV en parallèle pour une offre d'emploi.
    """
    try:
        logger.info(f"Analyse batch de {len(request.cv_urls)} CV")
        
        task = process_batch_cvs_task.delay(
            cv_urls=request.cv_urls,
            job_description=request.job.description,
            job_skills=request.job.skills,
            min_experience=request.job.min_experience
        )
        
        return AsyncTaskResponse(
            task_id=task.id,
            status="pending",
            message=f"Tâche batch créée pour {len(request.cv_urls)} CV"
        )
        
    except Exception as e:
        logger.error(f"Erreur lors de la création de la tâche batch: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Erreur: {str(e)}")


@app.get("/tasks/{task_id}")
async def get_task_status(task_id: str):
    """
    Récupère le statut et les résultats d'une tâche asynchrone.
    """
    from celery.result import AsyncResult
    from src.tasks.celery_app import celery_app
    
    task_result = AsyncResult(task_id, app=celery_app)
    
    if task_result.ready():
        if task_result.successful():
            return {
                "task_id": task_id,
                "status": "completed",
                "result": task_result.result
            }
        else:
            return {
                "task_id": task_id,
                "status": "failed",
                "error": str(task_result.info)
            }
    else:
        return {
            "task_id": task_id,
            "status": "pending",
            "message": "Tâche en cours de traitement"
        }


@app.post("/upload-cv")
async def upload_cv(file: UploadFile = File(...)):
    """
    Upload un CV (PDF) et retourne le chemin pour analyse.
    
    Note: En production, sauvegardez le fichier et retournez l'URL.
    """
    # Créer le dossier uploads s'il n'existe pas
    upload_dir = "uploads/cv"
    os.makedirs(upload_dir, exist_ok=True)
    
    # Sauvegarder le fichier
    file_path = os.path.join(upload_dir, f"{datetime.now().timestamp()}_{file.filename}")
    
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    return {
        "message": "CV uploadé avec succès",
        "file_path": file_path,
        "filename": file.filename
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

