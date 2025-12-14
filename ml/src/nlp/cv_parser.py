"""
Module pour l'extraction et l'analyse des données depuis un CV.
"""

import json
import os
import re
from typing import Dict, List
from datetime import datetime

from .nlp_loader import get_nlp
from ..data_processing.text_cleaner import clean_text, extract_sections
from ..utils.paths import get_data_dir


# =========================
# Chargement des ressources
# =========================

DATA_DIR = get_data_dir()

with open(os.path.join(DATA_DIR, "hard_skills.json"), "r", encoding="utf-8") as f:
    HARD_SKILLS = set(json.load(f))

with open(os.path.join(DATA_DIR, "soft_skills.json"), "r", encoding="utf-8") as f:
    SOFT_SKILLS = set(json.load(f))

with open(os.path.join(DATA_DIR, "degrees.json"), "r", encoding="utf-8") as f:
    DEGREES = set(json.load(f))


# =========================
# EXTRACTION DES SKILLS
# =========================

def extract_hard_skills(text: str) -> List[str]:
    nlp = get_nlp()
    doc = nlp(text.lower())
    found = set()

    text_lower = text.lower()

    # Match direct
    for skill in HARD_SKILLS:
        if skill in text_lower:
            found.add(skill)

    # Match via lemmatisation
    for token in doc:
        lemma = token.lemma_.lower()
        if lemma in HARD_SKILLS:
            found.add(lemma)

    return sorted(found)


def extract_soft_skills(text: str) -> List[str]:
    found = set()
    text_lower = text.lower()

    for skill in SOFT_SKILLS:
        if skill in text_lower:
            found.add(skill)

    return sorted(found)


# =========================
# EDUCATION
# =========================

def extract_education(text: str) -> Dict:
    education = {
        "degrees": [],
        "institutions": [],
        "years": []
    }

    text_lower = text.lower()

    for degree in DEGREES:
        if degree in text_lower:
            education["degrees"].append(degree)

    year_pattern = r"\b(?:19|20)\d{2}\b"
    years = re.findall(year_pattern, text)
    education["years"] = sorted(set(int(y) for y in years))

    institution_keywords = [
        "university", "université", "college", "école",
        "school", "institute", "institut", "academy"
    ]

    for line in text.split("\n"):
        if any(k in line.lower() for k in institution_keywords):
            cleaned = clean_text(line)
            if 5 < len(cleaned) < 100:
                education["institutions"].append(cleaned)

    return education


# =========================
# EXPERIENCE
# =========================

def extract_experience(text: str) -> Dict:
    experience = {
        "positions": [],
        "companies": [],
        "total_years": 0
    }

    year_pattern = r"\b(?:19|20)\d{2}\b"
    years = sorted(int(y) for y in re.findall(year_pattern, text))

    if len(years) >= 2:
        min_year = min(years)
        max_year = max(years)
        current_year = datetime.now().year

        if max_year >= current_year - 1:
            experience["total_years"] = current_year - min_year
        else:
            experience["total_years"] = max_year - min_year

    position_keywords = [
        "developer", "engineer", "manager", "analyst",
        "consultant", "lead", "senior", "junior",
        "développeur", "ingénieur", "analyste", "responsable"
    ]

    for line in text.split("\n"):
        if any(k in line.lower() for k in position_keywords):
            cleaned = clean_text(line)
            if 3 < len(cleaned) < 80:
                experience["positions"].append(cleaned)

    company_keywords = ["inc", "ltd", "corp", "sarl", "sa", "sas"]

    for line in text.split("\n"):
        if any(k in line.lower() for k in company_keywords):
            cleaned = clean_text(line)
            if 3 < len(cleaned) < 80:
                experience["companies"].append(cleaned)

    return experience


# =========================
# PARSER GLOBAL
# =========================

def parse_cv(text: str) -> Dict:
    cleaned_text = clean_text(text)
    sections = extract_sections(cleaned_text)

    experience = extract_experience(cleaned_text)

    return {
        "hard_skills": extract_hard_skills(cleaned_text),
        "soft_skills": extract_soft_skills(cleaned_text),
        "education": extract_education(cleaned_text),
        "experience": experience,
        "sections": sections,
        "total_experience_years": experience["total_years"]
    }
