"""
Module pour la lecture et l'extraction de texte depuis les fichiers PDF.
"""
import pdfplumber
import PyPDF2
from typing import Optional
import logging

logger = logging.getLogger(__name__)


def extract_text_from_pdf(pdf_path: str, method: str = "pdfplumber") -> str:
    """
    Extrait le texte d'un fichier PDF.
    
    Args:
        pdf_path: Chemin vers le fichier PDF
        method: Méthode d'extraction ('pdfplumber' ou 'pypdf2')
    
    Returns:
        Texte extrait du PDF
    """
    text = ""
    
    try:
        if method == "pdfplumber":
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        elif method == "pypdf2":
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        else:
            raise ValueError(f"Méthode non supportée: {method}")
            
    except Exception as e:
        logger.error(f"Erreur lors de l'extraction du PDF {pdf_path}: {str(e)}")
        # Essayer avec l'autre méthode en cas d'échec
        if method == "pdfplumber":
            return extract_text_from_pdf(pdf_path, method="pypdf2")
        raise
    
    return text


def extract_text_from_pdf_url(cv_url: str) -> Optional[str]:
    """
    Extrait le texte d'un PDF depuis une URL.
    
    Args:
        cv_url: URL ou chemin vers le fichier PDF
    
    Returns:
        Texte extrait ou None en cas d'erreur
    """
    try:
        # Si c'est une URL HTTP/HTTPS, télécharger d'abord
        if cv_url.startswith(('http://', 'https://')):
            import requests
            import tempfile
            import os
            
            response = requests.get(cv_url, timeout=30)
            response.raise_for_status()
            
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                tmp_file.write(response.content)
                tmp_path = tmp_file.name
            
            try:
                text = extract_text_from_pdf(tmp_path)
            finally:
                os.unlink(tmp_path)
            
            return text
        else:
            # Chemin local
            return extract_text_from_pdf(cv_url)
            
    except Exception as e:
        logger.error(f"Erreur lors de l'extraction depuis l'URL {cv_url}: {str(e)}")
        return None

