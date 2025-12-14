"""
Module utilitaire pour gérer les chemins de fichiers de manière robuste.
"""
import os


def get_ml_root() -> str:
    """
    Retourne le chemin absolu vers le dossier racine ml/
    """
    return os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../../")
    )


def get_data_dir() -> str:
    """
    Retourne le chemin absolu vers ml/data/
    """
    return os.path.join(get_ml_root(), "data")
