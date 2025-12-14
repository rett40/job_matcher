"""
Module pour le nettoyage et la préparation du texte.
"""
import re
from typing import List
import unicodedata


def clean_text(text: str) -> str:
    """
    Nettoie le texte en supprimant les caractères indésirables et en normalisant.
    
    Args:
        text: Texte brut à nettoyer
    
    Returns:
        Texte nettoyé
    """
    if not text:
        return ""
    
    # Normaliser les caractères Unicode
    text = unicodedata.normalize('NFKD', text)
    
    # Supprimer les caractères de contrôle
    text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
    
    # Remplacer les multiples espaces par un seul
    text = re.sub(r'\s+', ' ', text)
    
    # Supprimer les espaces en début et fin
    text = text.strip()
    
    return text


def tokenize_text(text: str) -> List[str]:
    """
    Tokenise le texte en mots.
    
    Args:
        text: Texte à tokeniser
    
    Returns:
        Liste de tokens
    """
    # Nettoyer d'abord
    text = clean_text(text)
    
    # Tokenisation simple (peut être améliorée avec spaCy)
    tokens = re.findall(r'\b\w+\b', text.lower())
    
    return tokens


def extract_sections(text: str) -> dict:
    """
    Extrait les sections typiques d'un CV (expérience, éducation, compétences).
    
    Args:
        text: Texte du CV
    
    Returns:
        Dictionnaire avec les sections extraites
    """
    sections = {
        'experience': '',
        'education': '',
        'skills': '',
        'summary': ''
    }
    
    text_lower = text.lower()
    
    # Patterns pour identifier les sections
    section_patterns = {
        'experience': r'(experience|expérience|work experience|professional experience|employment|emploi)',
        'education': r'(education|éducation|formation|academic|études)',
        'skills': r'(skills|compétences|competencies|technical skills|hard skills)',
        'summary': r'(summary|résumé|profile|about|profil)'
    }
    
    lines = text.split('\n')
    current_section = None
    
    for i, line in enumerate(lines):
        line_lower = line.lower().strip()
        
        # Vérifier si c'est un en-tête de section
        for section_name, pattern in section_patterns.items():
            if re.search(pattern, line_lower) and len(line.strip()) < 50:
                current_section = section_name
                break
        
        # Ajouter la ligne à la section courante
        if current_section and current_section in sections:
            sections[current_section] += line + '\n'
    
    # Nettoyer les sections
    for key in sections:
        sections[key] = clean_text(sections[key])
    
    return sections

