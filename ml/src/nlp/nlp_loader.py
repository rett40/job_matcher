"""
Module pour charger et initialiser les modèles NLP.
"""
import spacy
import logging

logger = logging.getLogger(__name__)

# Variable globale pour stocker le modèle
_nlp_model = None


def load_nlp_model(model_name: str = "en_core_web_sm"):
    """
    Charge le modèle spaCy.
    
    Args:
        model_name: Nom du modèle spaCy à charger
    
    Returns:
        Modèle spaCy chargé
    """
    global _nlp_model
    
    if _nlp_model is None:
        try:
            _nlp_model = spacy.load(model_name)
            logger.info(f"Modèle NLP '{model_name}' chargé avec succès")
        except OSError:
            logger.error(f"Modèle '{model_name}' non trouvé. Installation: python -m spacy download {model_name}")
            raise
    
    return _nlp_model


def get_nlp():
    """
    Retourne le modèle NLP (le charge si nécessaire).
    
    Returns:
        Modèle spaCy
    """
    return load_nlp_model()

