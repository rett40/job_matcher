"""
Module pour la gestion des synonymes et du fuzzy matching des compétences.
"""
from typing import List, Set, Dict
from difflib import SequenceMatcher
import json
import os

# Charger les synonymes depuis un fichier JSON
from .paths import get_data_dir

SYNONYMS_FILE = os.path.join(get_data_dir(), "skill_synonyms.json")


def load_synonyms() -> Dict[str, List[str]]:
    """
    Charge le dictionnaire de synonymes depuis le fichier JSON.
    
    Returns:
        Dictionnaire de synonymes
    """
    if os.path.exists(SYNONYMS_FILE):
        with open(SYNONYMS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def get_synonyms(skill: str, synonyms_dict: Dict[str, List[str]] = None) -> Set[str]:
    """
    Retourne tous les synonymes d'une compétence.
    
    Args:
        skill: Compétence à rechercher
        synonyms_dict: Dictionnaire de synonymes (optionnel)
    
    Returns:
        Ensemble de synonymes incluant la compétence originale
    """
    if synonyms_dict is None:
        synonyms_dict = load_synonyms()
    
    skill_lower = skill.lower().strip()
    synonyms = {skill_lower}
    
    # Chercher dans le dictionnaire
    for key, values in synonyms_dict.items():
        if key.lower() == skill_lower or skill_lower in [v.lower() for v in values]:
            synonyms.add(key.lower())
            synonyms.update([v.lower() for v in values])
    
    return synonyms


def fuzzy_match(skill1: str, skill2: str, threshold: float = 0.8) -> bool:
    """
    Vérifie si deux compétences sont similaires (fuzzy matching).
    
    Args:
        skill1: Première compétence
        skill2: Deuxième compétence
        threshold: Seuil de similarité (0-1)
    
    Returns:
        True si les compétences sont similaires
    """
    skill1_lower = skill1.lower().strip()
    skill2_lower = skill2.lower().strip()
    
    # Correspondance exacte
    if skill1_lower == skill2_lower:
        return True
    
    # Vérifier les synonymes
    synonyms1 = get_synonyms(skill1_lower)
    synonyms2 = get_synonyms(skill2_lower)
    
    if synonyms1.intersection(synonyms2):
        return True
    
    # Similarité de séquence
    similarity = SequenceMatcher(None, skill1_lower, skill2_lower).ratio()
    if similarity >= threshold:
        return True
    
    # Vérifier si l'une contient l'autre
    if skill1_lower in skill2_lower or skill2_lower in skill1_lower:
        if min(len(skill1_lower), len(skill2_lower)) / max(len(skill1_lower), len(skill2_lower)) >= 0.7:
            return True
    
    return False


def match_skills_with_fuzzy(cv_skills: List[str], job_skills: List[str], 
                            threshold: float = 0.8) -> Dict[str, List[str]]:
    """
    Match les compétences avec fuzzy matching.
    
    Args:
        cv_skills: Compétences du CV
        job_skills: Compétences requises pour le poste
        threshold: Seuil de similarité
    
    Returns:
        Dictionnaire avec matched_skills et missing_skills
    """
    matched = []
    missing = []
    
    for job_skill in job_skills:
        found = False
        for cv_skill in cv_skills:
            if fuzzy_match(cv_skill, job_skill, threshold):
                matched.append(cv_skill)
                found = True
                break
        
        if not found:
            missing.append(job_skill)
    
    return {
        'matched_skills': list(set(matched)),
        'missing_skills': missing
    }

