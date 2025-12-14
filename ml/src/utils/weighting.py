"""
Module pour la pondération dynamique des compétences.
"""
from typing import List, Dict, Optional


class SkillWeighting:
    """
    Gère la pondération des compétences pour le calcul du score.
    """
    
    def __init__(self, default_weight: float = 1.0):
        """
        Initialise le système de pondération.
        
        Args:
            default_weight: Poids par défaut pour les compétences non pondérées
        """
        self.default_weight = default_weight
        self.weights: Dict[str, float] = {}
    
    def set_weight(self, skill: str, weight: float):
        """
        Définit le poids d'une compétence.
        
        Args:
            skill: Nom de la compétence
            weight: Poids (doit être > 0)
        """
        if weight <= 0:
            raise ValueError("Le poids doit être supérieur à 0")
        self.weights[skill.lower()] = weight
    
    def set_weights(self, weights: Dict[str, float]):
        """
        Définit les poids pour plusieurs compétences.
        
        Args:
            weights: Dictionnaire compétence -> poids
        """
        for skill, weight in weights.items():
            self.set_weight(skill, weight)
    
    def get_weight(self, skill: str) -> float:
        """
        Récupère le poids d'une compétence.
        
        Args:
            skill: Nom de la compétence
        
        Returns:
            Poids de la compétence
        """
        return self.weights.get(skill.lower(), self.default_weight)
    
    def calculate_weighted_score(self, matched_skills: List[str], 
                                total_skills: List[str]) -> float:
        """
        Calcule un score pondéré basé sur les compétences matchées.
        
        Args:
            matched_skills: Liste des compétences matchées
            total_skills: Liste de toutes les compétences requises
        
        Returns:
            Score pondéré (0-1)
        """
        if not total_skills:
            return 0.0
        
        total_weight = sum(self.get_weight(skill) for skill in total_skills)
        matched_weight = sum(self.get_weight(skill) for skill in matched_skills)
        
        if total_weight == 0:
            return 0.0
        
        return matched_weight / total_weight


def create_default_weighting() -> SkillWeighting:
    """
    Crée un système de pondération par défaut.
    
    Returns:
        Instance de SkillWeighting avec poids par défaut
    """
    return SkillWeighting(default_weight=1.0)


def create_critical_skills_weighting(critical_skills: List[str], 
                                     critical_weight: float = 2.0,
                                     default_weight: float = 1.0) -> SkillWeighting:
    """
    Crée un système de pondération avec des compétences critiques.
    
    Args:
        critical_skills: Liste des compétences critiques
        critical_weight: Poids pour les compétences critiques
        default_weight: Poids pour les autres compétences
    
    Returns:
        Instance de SkillWeighting configurée
    """
    weighting = SkillWeighting(default_weight=default_weight)
    
    for skill in critical_skills:
        weighting.set_weight(skill, critical_weight)
    
    return weighting

