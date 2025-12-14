from nlp.nlp_loader import nlp
import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(__file__))

with open(os.path.join(BASE_DIR, "data/hard_skills.json")) as f:
    HARD_SKILLS = json.load(f)

def extract_job_requirements(description, skills_from_db):
    doc = nlp(description.lower())

    extracted = set(skills_from_db)

    for token in doc:
        if token.lemma_ in HARD_SKILLS:
            extracted.add(token.lemma_)

    return list(extracted)
