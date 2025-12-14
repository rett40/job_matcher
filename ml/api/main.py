from fastapi import FastAPI
from pydantic import BaseModel
from nlp.cv_parser import parse_cv
from nlp.job_parser import extract_job_requirements
from nlp.matcher import compute_match
from services.pdf_reader import extract_text_from_pdf

app = FastAPI()

class Job(BaseModel):
    description: str
    skills: list[str]
    min_experience: int

class Request(BaseModel):
    cv_path: str
    job: Job


@app.post("/analyze")
def analyze(req: Request):
    text = extract_text_from_pdf(req.cv_path)

    cv_data = parse_cv(text)
    job_skills = extract_job_requirements(
        req.job.description,
        req.job.skills
    )

    result = compute_match(cv_data, job_skills, req.job.min_experience)

    return {
        "match_score": result["score"],
        "cv": cv_data,
        "job_skills": job_skills,
        "missing_skills": result["missing_skills"],
        "analysis": result["analysis"]
    }
