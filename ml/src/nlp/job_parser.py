"""
Module pour l'extraction des exigences depuis une description de poste.
"""
import json
import os
import re
from typing import Dict, List, Optional

from .nlp_loader import get_nlp
from ..data_processing.text_cleaner import clean_text
from ..utils.paths import get_data_dir

BASE_DIR = get_data_dir()

# Charger les données de référence
with open(os.path.join(BASE_DIR, "hard_skills.json"), 'r', encoding='utf-8') as f:
    HARD_SKILLS = set(json.load(f))

with open(os.path.join(BASE_DIR, "soft_skills.json"), 'r', encoding='utf-8') as f:
    SOFT_SKILLS = set(json.load(f))

with open(os.path.join(BASE_DIR, "degrees.json"), 'r', encoding='utf-8') as f:
    DEGREES = set(json.load(f))


def extract_skills_from_description(description: str, skills_from_db: Optional[List[str]] = None) -> List[str]:
    """
    Extrait les compétences depuis la description du poste.
    
    Args:
        description: Description complète du poste
        skills_from_db: Compétences déjà enregistrées en base (optionnel)
    
    Returns:
        Liste des compétences extraites
    """
    extracted = set()
    
    # Ajouter les compétences de la base de données
    if skills_from_db:
        extracted.update([s.lower() for s in skills_from_db])
    
    # Nettoyer et normaliser le texte
    cleaned_text = clean_text(description.lower())
    
    # Recherche directe dans le texte
    for skill in HARD_SKILLS:
        if skill.lower() in cleaned_text:
            extracted.add(skill.lower())
    
    # Recherche avec NLP et lemmatisation
    nlp = get_nlp()
    doc = nlp(cleaned_text)
    
    for token in doc:
        lemma = token.lemma_.lower()
        if lemma in HARD_SKILLS:
            extracted.add(lemma)
    
    # Recherche de n-grams
    for skill in HARD_SKILLS:
        if ' ' in skill and skill.lower() in cleaned_text:
            extracted.add(skill.lower())
    
    return list(extracted)


def extract_soft_skills_from_description(description: str) -> List[str]:
    """
    Extrait les soft skills depuis la description du poste.
    
    Args:
        description: Description du poste
    
    Returns:
        Liste des soft skills extraites
    """
    found = []
    text_lower = description.lower()
    
    for skill in SOFT_SKILLS:
        if skill.lower() in text_lower:
            found.append(skill.lower())
    
    return found


def extract_education_requirement(description: str) -> Dict[str, any]:
    """
    Extrait les exigences d'éducation depuis la description du poste.
    
    Args:
        description: Description du poste
    
    Returns:
        Dictionnaire avec les exigences d'éducation
    """
    education_req = {
        'required_degrees': [],
        'minimum_level': None
    }
    
    text_lower = description.lower()
    
    # Extraire les diplômes mentionnés
    for degree in DEGREES:
        if degree.lower() in text_lower:
            education_req['required_degrees'].append(degree)
    
    # Détecter le niveau minimum (bachelor, master, phd, etc.)
    level_keywords = {
        'phd': ['phd', 'doctorate', 'doctorat'],
        'master': ['master', 'masters', 'maîtrise'],
        'bachelor': ['bachelor', 'bachelors', 'licence', 'baccalaureate'],
        'high_school': ['high school', 'lycée', 'bac']
    }
    
    for level, keywords in level_keywords.items():
        if any(keyword in text_lower for keyword in keywords):
            education_req['minimum_level'] = level
            break
    
    return education_req


def extract_experience_requirement(description: str) -> int:
    """
    Extrait l'exigence d'expérience minimum depuis la description.
    
    Args:
        description: Description du poste
    
    Returns:
        Nombre d'années d'expérience minimum requis (0 si non spécifié)
    """
    text_lower = description.lower()
    
    # Patterns pour détecter les années d'expérience
    patterns = [
        r'(\d+)\+?\s*(?:years?|ans?|années?)\s*(?:of\s*)?(?:experience|expérience)',
        r'(?:minimum|min|at least|au moins)\s*(\d+)\s*(?:years?|ans?|années?)',
        r'(\d+)\s*(?:years?|ans?|années?)\s*(?:minimum|min)'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text_lower)
        if match:
            try:
                years = int(match.group(1))
                return years
            except ValueError:
                continue
    
    return 0


def extract_job_requirements(description: str, 
                            skills_from_db: Optional[List[str]] = None,
                            min_experience: Optional[int] = None) -> Dict[str, any]:
    """
    Extrait toutes les exigences depuis une description de poste.
    
    Args:
        description: Description complète du poste
        skills_from_db: Compétences déjà enregistrées (optionnel)
        min_experience: Expérience minimum déjà connue (optionnel)
    
    Returns:
        Dictionnaire avec toutes les exigences extraites
    """
    # Nettoyer le texte
    cleaned_description = clean_text(description)
    
    # Extraire les informations
    job_requirements = {
        'hard_skills': extract_skills_from_description(cleaned_description, skills_from_db),
        'soft_skills': extract_soft_skills_from_description(cleaned_description),
        'education': extract_education_requirement(cleaned_description),
        'min_experience_years': min_experience or extract_experience_requirement(cleaned_description),
        'description': cleaned_description
    }
    
    return job_requirements

