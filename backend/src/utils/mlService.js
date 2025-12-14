/**
 * Service de matching local (fallback si ML API n'est pas disponible)
 * Utilisé comme solution de secours
 */
function cleanText(text) {
  if (!text) return '';
  return text
    .toLowerCase()
    .replace(/[^a-z0-9\s]/g, '')
    .replace(/\s+/g, ' ')
    .trim();
}

function normalizeSkills(skills) {
  if (!Array.isArray(skills)) return [];
  return skills.map(s => cleanText(s)).filter(Boolean);
}

/**
 * Matching basique (fallback)
 */
function matchCVToJob(cvData, jobData) {
  const cvSkills = normalizeSkills(cvData.skills || []);
  const jobSkills = normalizeSkills(jobData.required_skills || []);

  const matchedSkills = cvSkills.filter(skill =>
    jobSkills.some(js => js.includes(skill) || skill.includes(js))
  );

  const missingSkills = jobSkills.filter(skill =>
    !cvSkills.some(cs => cs.includes(skill) || skill.includes(cs))
  );

  const score = jobSkills.length
    ? (matchedSkills.length / jobSkills.length) * 100
    : 0;

  return {
    match_score: parseFloat(score.toFixed(2)),
    matched_skills: matchedSkills,
    missing_skills: missingSkills,
    cv_skills: cvSkills,
    total_experience_years: 0,
    education_match: {},
    experience_match: {},
    analysis: {}
  };
}

module.exports = { matchCVToJob };

