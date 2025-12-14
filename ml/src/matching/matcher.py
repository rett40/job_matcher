"""
Module pour le matching et le scoring des candidats avec les offres d'emploi.
"""
from typing import Dict, List, Optional
from ..utils.synonyms import match_skills_with_fuzzy
from ..utils.weighting import SkillWeighting, create_default_weighting


def match_skills(cv_skills: List[str], job_skills: List[str], 
                use_fuzzy: bool = True,
                skill_weighting: Optional[SkillWeighting] = None) -> Dict[str, any]:
    """
    Match les compétences du CV avec celles requises pour le poste.
    
    Args:
        cv_skills: Compétences du candidat
        job_skills: Compétences requises pour le poste
        use_fuzzy: Utiliser le fuzzy matching
        skill_weighting: Système de pondération (optionnel)
    
    Returns:
        Dictionnaire avec matched_skills, missing_skills et score
    """
    if not job_skills:
        return {
            'matched_skills': [],
            'missing_skills': [],
            'score': 1.0
        }
    
    if use_fuzzy:
        result = match_skills_with_fuzzy(cv_skills, job_skills)
        matched = result['matched_skills']
        missing = result['missing_skills']
    else:
        # Matching exact
        cv_skills_lower = [s.lower() for s in cv_skills]
        job_skills_lower = [s.lower() for s in job_skills]
        
        matched = list(set(cv_skills_lower) & set(job_skills_lower))
        missing = [s for s in job_skills_lower if s not in cv_skills_lower]
    
    # Calculer le score
    if skill_weighting:
        score = skill_weighting.calculate_weighted_score(matched, job_skills)
    else:
        score = len(matched) / max(len(job_skills), 1)
    
    return {
        'matched_skills': matched,
        'missing_skills': missing,
        'score': min(score, 1.0)
    }


def match_education(cv_education: Dict[str, any], job_education: Dict[str, any]) -> Dict[str, any]:
    """
    Match l'éducation du candidat avec les exigences du poste.
    
    Args:
        cv_education: Informations d'éducation du CV
        job_education: Exigences d'éducation du poste
    
    Returns:
        Dictionnaire avec match status et score
    """
    cv_degrees = [d.lower() for d in cv_education.get('degrees', [])]
    required_degrees = [d.lower() for d in job_education.get('required_degrees', [])]
    
    # Si aucune exigence spécifique, retourner un match neutre
    if not required_degrees and not job_education.get('minimum_level'):
        return {
            'match': True,
            'score': 0.5,  # Score neutre
            'details': 'Aucune exigence d\'éducation spécifiée'
        }
    
    # Vérifier si le candidat a un des diplômes requis
    if required_degrees:
        has_required = any(degree in cv_degrees for degree in required_degrees)
        if has_required:
            return {
                'match': True,
                'score': 1.0,
                'details': 'Diplôme requis trouvé'
            }
    
    # Vérifier le niveau minimum
    minimum_level = job_education.get('minimum_level')
    if minimum_level:
        level_hierarchy = {
            'phd': 4,
            'master': 3,
            'bachelor': 2,
            'high_school': 1
        }
        
        required_level = level_hierarchy.get(minimum_level, 0)
        
        # Vérifier si le candidat a un niveau équivalent ou supérieur
        # (simplifié - peut être amélioré)
        if cv_degrees:
            # Si le candidat a des diplômes, on suppose qu'il a au moins un bachelor
            candidate_level = 2  # Par défaut
            if any('phd' in d or 'doctorat' in d for d in cv_degrees):
                candidate_level = 4
            elif any('master' in d or 'maîtrise' in d for d in cv_degrees):
                candidate_level = 3
            
            if candidate_level >= required_level:
                return {
                    'match': True,
                    'score': 1.0,
                    'details': f'Niveau d\'éducation requis atteint ({minimum_level})'
                }
            else:
                return {
                    'match': False,
                    'score': candidate_level / required_level if required_level > 0 else 0,
                    'details': f'Niveau d\'éducation insuffisant (requis: {minimum_level})'
                }
    
    # Si le candidat a des diplômes mais aucun match spécifique
    if cv_degrees:
        return {
            'match': True,
            'score': 0.7,
            'details': 'Diplômes trouvés mais pas de correspondance exacte'
        }
    
    return {
        'match': False,
        'score': 0.0,
        'details': 'Aucun diplôme trouvé'
    }


def match_experience(cv_experience_years: int, job_min_experience: int) -> Dict[str, any]:
    """
    Match l'expérience du candidat avec l'exigence du poste.
    
    Args:
        cv_experience_years: Nombre d'années d'expérience du candidat
        job_min_experience: Expérience minimum requise
    
    Returns:
        Dictionnaire avec match status et score
    """
    if job_min_experience == 0:
        return {
            'match': True,
            'score': 1.0,
            'details': 'Aucune exigence d\'expérience'
        }
    
    if cv_experience_years >= job_min_experience:
        # Score proportionnel avec bonus si expérience supérieure
        excess = cv_experience_years - job_min_experience
        score = 1.0 + min(excess / job_min_experience, 0.2)  # Bonus max 20%
        score = min(score, 1.0)
        
        return {
            'match': True,
            'score': score,
            'details': f'Expérience suffisante ({cv_experience_years} ans)'
        }
    else:
        # Score proportionnel si expérience insuffisante
        score = cv_experience_years / job_min_experience if job_min_experience > 0 else 0
        
        return {
            'match': False,
            'score': max(score, 0.0),
            'details': f'Expérience insuffisante ({cv_experience_years}/{job_min_experience} ans)'
        }


def compute_match(cv_data: Dict[str, any], 
                 job_requirements: Dict[str, any],
                 skill_weighting: Optional[SkillWeighting] = None,
                 weights: Optional[Dict[str, float]] = None) -> Dict[str, any]:
    """
    Calcule le score de compatibilité global entre un CV et une offre d'emploi.
    
    Args:
        cv_data: Données extraites du CV
        job_requirements: Exigences extraites de l'offre
        skill_weighting: Système de pondération des compétences (optionnel)
        weights: Poids pour les différents critères (optionnel)
            Format: {'skills': 0.5, 'experience': 0.3, 'education': 0.2}
    
    Returns:
        Dictionnaire avec le score global et l'analyse détaillée
    """
    # Poids par défaut
    default_weights = {
        'skills': 0.5,
        'experience': 0.3,
        'education': 0.2
    }
    
    if weights:
        default_weights.update(weights)
    
    # Normaliser les poids
    total_weight = sum(default_weights.values())
    if total_weight > 0:
        for key in default_weights:
            default_weights[key] /= total_weight
    
    # Matching des compétences
    cv_hard_skills = cv_data.get('hard_skills', [])
    job_hard_skills = job_requirements.get('hard_skills', [])
    
    skills_match = match_skills(
        cv_hard_skills, 
        job_hard_skills,
        use_fuzzy=True,
        skill_weighting=skill_weighting or create_default_weighting()
    )
    
    # Matching de l'expérience
    cv_experience = cv_data.get('total_experience_years', 0)
    job_min_experience = job_requirements.get('min_experience_years', 0)
    
    experience_match = match_experience(cv_experience, job_min_experience)
    
    # Matching de l'éducation
    cv_education = cv_data.get('education', {})
    job_education = job_requirements.get('education', {})
    
    education_match = match_education(cv_education, job_education)
    
    # Calcul du score global
    global_score = (
        skills_match['score'] * default_weights['skills'] +
        experience_match['score'] * default_weights['experience'] +
        education_match['score'] * default_weights['education']
    )
    
    # Analyse des forces et faiblesses
    strengths = []
    weaknesses = []
    
    if skills_match['score'] >= 0.8:
        strengths.append(f"Excellent match des compétences ({len(skills_match['matched_skills'])}/{len(job_hard_skills)})")
    elif skills_match['score'] < 0.5:
        weaknesses.append(f"Compétences manquantes: {', '.join(skills_match['missing_skills'][:5])}")
    
    if experience_match['score'] >= 1.0:
        strengths.append(f"Expérience suffisante ({cv_experience} ans)")
    elif experience_match['score'] < 0.7:
        weaknesses.append(experience_match['details'])
    
    if education_match['score'] >= 0.8:
        strengths.append("Éducation conforme aux exigences")
    elif education_match['score'] < 0.5:
        weaknesses.append(education_match['details'])
    
    # Recommandations
    recommendations = []
    if skills_match['missing_skills']:
        recommendations.append(f"Considérer une formation sur: {', '.join(skills_match['missing_skills'][:3])}")
    if experience_match['score'] < 1.0:
        recommendations.append("Le candidat pourrait bénéficier de plus d'expérience")
    
    return {
        'match_score': round(global_score * 100, 2),
        'matched_skills': skills_match['matched_skills'],
        'missing_skills': skills_match['missing_skills'],
        'cv_skills': cv_hard_skills,
        'education_match': education_match,
        'experience_match': experience_match,
        'total_experience_years': cv_experience,
        'analysis': {
            'skills_score': round(skills_match['score'] * 100, 2),
            'experience_score': round(experience_match['score'] * 100, 2),
            'education_score': round(education_match['score'] * 100, 2),
            'strengths': strengths,
            'weaknesses': weaknesses,
            'recommendations': recommendations
        }
    }

