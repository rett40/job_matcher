// src/controllers/applicationController.js

import { Application, Job, User, Skill } from '../models/index.js';
import * as mlService from '../services/mlService.js';
import path from 'path';
import { matchCVToJob } from '../utils/mlService.js';

/**
 * Applique à une offre d'emploi avec analyse ML du CV
 */
export async function applyToJob(req, res) {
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
    const cvPath = path.join('..', '..', 'uploads/cv', req.file.filename);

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

      // Vérifier si le service ML est disponible
      const mlAvailable = await mlService.healthCheck();
      
      let mlResults;
      if (mlAvailable) {
        try {
          // Utiliser le service ML Python
          mlResults = await mlService.analyzeCVSync(cvPath, jobData);
          console.log('✅ ML Analysis completed:', mlResults.match_score);
        } catch (mlError) {
          console.warn('⚠️ ML Service error, using fallback:', mlError.message);
          // Fallback vers le matching basique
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
      await app.update({
        match_score: mlResults.match_score,
        matched_skills: mlResults.matched_skills,
        missing_skills: mlResults.missing_skills,
        cv_skills: mlResults.cv_skills,
        ml_analysis: JSON.stringify({
          total_experience_years: mlResults.total_experience_years,
          education_match: mlResults.education_match,
          experience_match: mlResults.experience_match,
          analysis: mlResults.analysis
        })
      });

    } catch (mlError) {
      console.error("❌ ML processing error:", mlError);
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
export async function listApplicationsForRecruiter(req, res) {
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
export async function updateApplicationStatus(req, res) {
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
export async function listApplicationsForCandidate(req, res) {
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
