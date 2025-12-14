// src/controllers/applicationController.js

const { Application, Job, User, Skill } = require('../models/index');
const mlService = require('../services/mlService');
const path = require('path');
const { matchCVToJob } = require('../utils/mlService');

/**
 * Applique à une offre d'emploi avec analyse ML du CV
 */
async function applyToJob(req, res) {
  const jobId = parseInt(req.params.jobId, 10);
  if (isNaN(jobId)) return res.status(400).json({ error: 'Invalid job ID' });

  const { full_name, email, cover_letter } = req.body;

  try {
    const job = await Job.findByPk(jobId);
    if (!job) return res.status(404).json({ error: 'Job not found' });

    const existing = await Application.findOne({
      where: { job_id: jobId, candidate_id: req.user.id }
    });
    if (existing) return res.status(400).json({ error: 'Already applied' });

    if (!req.file) {
      return res.status(400).json({ error: "CV (PDF) is required" });
    }

    const cvUrl = "/uploads/cv/" + req.file.filename;
    // Construire le chemin absolu vers le fichier CV
    const cvPath = path.join(process.cwd(), 'uploads', 'cv', req.file.filename);
    
    // Vérifier que le fichier existe
    const fs = require('fs');
    if (!fs.existsSync(cvPath)) {
      return res.status(400).json({ error: "CV file not found after upload" });
    }

    // Créer la candidature
    const app = await Application.create({
      job_id: jobId,
      candidate_id: req.user.id,
      full_name,
      email,
      cover_letter,
      cv_url: cvUrl,
      status: 'pending'
    });

    // 🔹 ANALYSE ML AVEC SERVICE PYTHON
    try {
      console.log('📋 Starting ML analysis for application:', app.id);
      console.log('📄 CV Path:', cvPath);
      
      // Récupérer les compétences requises pour le poste
      const jobSkills = await Skill.findAll({
        include: [{
          model: Job,
          as: 'jobs',
          where: { id: jobId },
          through: { attributes: [] }
        }]
      });

      const jobData = {
        description: job.description || '',
        skills: jobSkills.map(s => s.name),
        min_experience: job.min_experience || 0
      };

      console.log('💼 Job data:', {
        description_length: jobData.description.length,
        skills_count: jobData.skills.length,
        min_experience: jobData.min_experience
      });

      // Vérifier si le service ML est disponible
      console.log('🔍 Checking ML service health...');
      const mlAvailable = await mlService.healthCheck();
      console.log('🏥 ML Service available:', mlAvailable);
      
      let mlResults;
      if (mlAvailable) {
        try {
          // Utiliser le service ML Python
          console.log('🚀 Calling ML service...');
          mlResults = await mlService.analyzeCVSync(cvPath, jobData);
          console.log('✅ ML Analysis completed:', {
            match_score: mlResults.match_score,
            matched_skills_count: mlResults.matched_skills?.length || 0,
            missing_skills_count: mlResults.missing_skills?.length || 0,
            cv_skills_count: mlResults.cv_skills?.length || 0
          });
        } catch (mlError) {
          console.error('⚠️ ML Service error:', mlError.message);
          console.error('Stack:', mlError.stack);
          // Fallback vers le matching basique
          console.log('🔄 Using fallback matching...');
          mlResults = matchCVToJob(
            { skills: [] },
            { required_skills: jobData.skills }
          );
        }
      } else {
        console.warn('⚠️ ML Service not available, using fallback');
        mlResults = matchCVToJob(
          { skills: [] },
          { required_skills: jobData.skills }
        );
      }

      // Mettre à jour la candidature avec les résultats ML
      console.log('💾 Saving ML results to database...');
      await app.update({
        match_score: mlResults.match_score || 0,
        matched_skills: mlResults.matched_skills || [],
        missing_skills: mlResults.missing_skills || [],
        cv_skills: mlResults.cv_skills || [],
        ml_analysis: JSON.stringify({
          total_experience_years: mlResults.total_experience_years || 0,
          education_match: mlResults.education_match || {},
          experience_match: mlResults.experience_match || {},
          analysis: mlResults.analysis || {}
        })
      });
      console.log('✅ ML results saved successfully');

    } catch (mlError) {
      console.error("❌ ML processing error:", mlError.message);
      console.error("Stack:", mlError.stack);
      // Ne pas faire échouer la candidature si l'analyse ML échoue
      // La candidature est déjà créée, on continue sans les résultats ML
    }

    // Recharger l'application avec les données mises à jour
    const updatedApp = await Application.findByPk(app.id, {
      include: [
        { model: Job, as: 'job' }
      ]
    });

    return res.status(201).json({
      message: "Application submitted successfully!",
      application: updatedApp
    });

  } catch (err) {
    console.error("❌ applyToJob error:", err);
    return res.status(500).json({ error: "Server error", details: err.message });
  }
}

/**
 * Lister les candidatures pour un recruteur
 */
async function listApplicationsForRecruiter(req, res) {
  try {
    const jobs = await Job.findAll({
      where: { recruiter_id: req.user.id }
    });

    const jobIds = jobs.map(j => j.id);

    const apps = await Application.findAll({
      where: { job_id: jobIds },
      include: [
        { model: User, as: 'candidate', attributes: ['id','email','first_name','last_name'] },
        { model: Job, as: 'job' }
      ]
    });

    return res.json(apps);

  } catch (err) {
    console.error("listApplicationsForRecruiter error:", err);
    return res.status(500).json({ error: "Server error" });
  }
}

/**
 * Mettre à jour le statut d'une candidature
 */
async function updateApplicationStatus(req, res) {
  const { id } = req.params;
  const { status } = req.body;

  try {
    const app = await Application.findByPk(id);
    if (!app) return res.status(404).json({ error: 'Application not found' });

    const job = await Job.findByPk(app.job_id);
    if (job.recruiter_id !== req.user.id) {
      return res.status(403).json({ error: 'Forbidden' });
    }

    await app.update({ status });

    return res.json({ message: "Status updated", application: app });

  } catch (err) {
    console.error("updateApplicationStatus error:", err);
    return res.status(500).json({ error: "Server error" });
  }
}

/**
 * Lister les candidatures pour un candidat
 */
async function listApplicationsForCandidate(req, res) {
  try {
    const apps = await Application.findAll({
      where: { candidate_id: req.user.id },
      include: [
        { model: User, as: 'candidate', attributes: ['id','email','first_name','last_name'] },
        { model: Job, as: 'job', include: [{ model: Skill, as: 'skills', through: { attributes: [] } }] }
      ]
    });

    return res.json(apps);

  } catch (err) {
    console.error("listApplicationsForCandidate error:", err);
    return res.status(500).json({ error: "Server error" });
  }
}

module.exports = {
  applyToJob,
  listApplicationsForRecruiter,
  updateApplicationStatus,
  listApplicationsForCandidate
};
