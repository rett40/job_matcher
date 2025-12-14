"""
Module de validation pour les entrées de l'API ML.
"""
from typing import Optional, List
import re
import os


def validate_cv_url(cv_url: str) -> bool:
    """
    Valide qu'une URL de CV est valide.
    
    Args:
        cv_url: URL ou chemin vers le CV
    
    Returns:
        True si valide, False sinon
    """
    if not cv_url or not isinstance(cv_url, str):
        return False
    
    # Vérifier si c'est une URL HTTP/HTTPS
    if cv_url.startswith(('http://', 'https://')):
        return True
    
    # Vérifier si c'est un chemin de fichier valide
    if os.path.exists(cv_url):
        # Vérifier l'extension
        if cv_url.lower().endswith('.pdf'):
            return True
    
    return False


def validate_job_description(description: str) -> bool:
    """
    Valide qu'une description de poste n'est pas vide.
    
    Args:
        description: Description du poste
    
    Returns:
        True si valide, False sinon
    """
    if not description or not isinstance(description, str):
        return False
    
    # Description doit avoir au moins 10 caractères
    if len(description.strip()) < 10:
        return False
    
    return True


def validate_skills(skills: Optional[List[str]]) -> bool:
    """
    Valide une liste de compétences.
    
    Args:
        skills: Liste de compétences
    
    Returns:
        True si valide, False sinon
    """
    if skills is None:
        return True  # Optionnel
    
    if not isinstance(skills, list):
        return False
    
    # Vérifier que tous les éléments sont des strings non vides
    for skill in skills:
        if not isinstance(skill, str) or not skill.strip():
            return False
    
    return True


def validate_experience(min_experience: Optional[int]) -> bool:
    """
    Valide l'expérience minimum.
    
    Args:
        min_experience: Nombre d'années d'expérience
    
    Returns:
        True si valide, False sinon
    """
    if min_experience is None:
        return True  # Optionnel
    
    if not isinstance(min_experience, int):
        return False
    
    # Expérience doit être entre 0 et 50 ans
    if min_experience < 0 or min_experience > 50:
        return False
    
    return True


def sanitize_text(text: str, max_length: int = 10000) -> str:
    """
    Nettoie et limite la longueur d'un texte.
    
    Args:
        text: Texte à nettoyer
        max_length: Longueur maximale
    
    Returns:
        Texte nettoyé
    """
    if not text:
        return ""
    
    # Limiter la longueur
    if len(text) > max_length:
        text = text[:max_length]
    
    # Supprimer les caractères de contrôle
    text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
    
    return text.strip()

