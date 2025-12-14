const { Job, Skill, JobSkill, User } = require('../models');

// Créer un job
async function createJob(req, res) {
  const { title, description, location, company, min_experience, max_experience, skills } = req.body;
  try {
    const job = await Job.create({ 
      title, description, location, company, min_experience, max_experience, recruiter_id: req.user.id 
    });

    // Associer les skills
    if (Array.isArray(skills) && skills.length) {
      for (const name of skills) {
        const [skill] = await Skill.findOrCreate({ where: { name } });
        await JobSkill.create({ job_id: job.id, skill_id: skill.id });
      }
    }

    return res.status(201).json(job);
  } catch (err) {
    console.error('createJob error', err);
    return res.status(500).json({ error: 'Server error' });
  }
}

// Lister tous les jobs
async function listJobs(req, res) {
  const jobs = await Job.findAll({ 
    include: [
      { model: Skill, as: 'skills', through: { attributes: [] } },
      { model: User, as: 'recruiter', attributes: ['id','email','first_name','last_name'] }
    ]
  });
  return res.json(jobs);
}

// Obtenir un job par ID
async function getJob(req, res) {
  const jobId = parseInt(req.params.id, 10); // Utiliser "id" car la route est /:id
  if (isNaN(jobId)) return res.status(400).json({ error: 'Invalid job ID' });

  const job = await Job.findByPk(jobId, { 
    include: [
      { model: Skill, as: 'skills', through: { attributes: [] } },
      { model: User, as: 'recruiter', attributes: ['id','email','first_name','last_name'] }
    ]
  });

  if (!job) return res.status(404).json({ error: 'Job not found' });

  return res.json(job);
}

// Mettre à jour un job
async function updateJob(req, res) {
  const job = await Job.findByPk(req.params.id);
  if (!job) return res.status(404).json({ error: 'Job not found' });
  if (job.recruiter_id !== req.user.id) return res.status(403).json({ error: 'Forbidden' });

  const { title, description, location, company, min_experience, max_experience, skills } = req.body;
  await job.update({ title, description, location, company, min_experience, max_experience });

  if (Array.isArray(skills)) {
    await JobSkill.destroy({ where: { job_id: job.id } });
    for (const name of skills) {
      const [skill] = await Skill.findOrCreate({ where: { name } });
      await JobSkill.create({ job_id: job.id, skill_id: skill.id });
    }
  }

  return res.json(job);
}

// Supprimer un job
async function deleteJob(req, res) {
  const job = await Job.findByPk(req.params.id);
  if (!job) return res.status(404).json({ error: 'Job not found' });
  if (job.recruiter_id !== req.user.id) return res.status(403).json({ error: 'Forbidden' });

  await job.destroy();
  return res.json({ ok: true });
}

// Obtenir les jobs du recruteur connecté
async function getMyJobs(req, res) {
  try {
    const jobs = await Job.findAll({ 
      where: { recruiter_id: req.user.id },
      include: [
        { model: Skill, as: 'skills', through: { attributes: [] } },
        { model: User, as: 'recruiter', attributes: ['id','email','first_name','last_name'] }
      ]
    });
    return res.json(jobs);
  } catch (err) {
    console.error('getMyJobs error', err);
    return res.status(500).json({ error: 'Server error' });
  }
}

module.exports = { createJob, listJobs, getJob, updateJob, deleteJob, getMyJobs };
