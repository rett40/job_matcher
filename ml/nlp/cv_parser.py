from nlp.nlp_loader import nlp
import json
import os
import re
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(__file__))

with open(os.path.join(BASE_DIR, "data/hard_skills.json")) as f:
    HARD_SKILLS = json.load(f)

with open(os.path.join(BASE_DIR, "data/soft_skills.json")) as f:
    SOFT_SKILLS = json.load(f)

with open(os.path.join(BASE_DIR, "data/degrees.json")) as f:
    DEGREES = json.load(f)


def extract_skills(text):
    doc = nlp(text)
    found = set()

    for token in doc:
        if token.lemma_.lower() in HARD_SKILLS:
            found.add(token.lemma_.lower())

    return list(found)


def extract_soft_skills(text):
    return [s for s in SOFT_SKILLS if s in text]


def extract_education(text):
    for degree in DEGREES:
        if degree.lower() in text:
            return degree
    return "unknown"


def extract_experience_years(text):
    years = re.findall(r"(20\d{2})", text)
    years = list(map(int, years))

    if len(years) >= 2:
        return max(years) - min(years)
    return 0


def parse_cv(text):
    return {
        "hard_skills": extract_skills(text),
        "soft_skills": extract_soft_skills(text),
        "education": extract_education(text),
        "experience_years": extract_experience_years(text)
    }
