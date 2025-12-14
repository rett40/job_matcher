def compute_match(cv, job_skills, min_exp):
    matched = list(set(cv["hard_skills"]) & set(job_skills))
    missing = list(set(job_skills) - set(cv["hard_skills"]))

    skill_score = len(matched) / max(len(job_skills), 1)
    exp_score = min(cv["experience_years"] / max(min_exp, 1), 1)
    edu_score = 1 if cv["education"] != "unknown" else 0
    soft_score = min(len(cv["soft_skills"]) / 3, 1)

    total = (
        skill_score * 0.55 +
        exp_score * 0.25 +
        soft_score * 0.10 +
        edu_score * 0.10
    )

    return {
        "score": round(total * 100, 2),
        "matched_skills": matched,
        "missing_skills": missing,
        "analysis": {
            "skills_match": skill_score,
            "experience_match": exp_score
        }
    }
