const { Skill, CandidateSkill, User } = require('../models');


async function listSkills(req, res) {
const skills = await Skill.findAll();
return res.json(skills);
}


async function createSkill(req, res) {
const { name } = req.body;
if (!name) return res.status(400).json({ error: 'Skill name required' });
const [skill] = await Skill.findOrCreate({ where: { name } });
return res.status(201).json(skill);
}


async function getCandidateSkills(req, res) {
try {
const user = await User.findByPk(req.user.id, {
  include: [{ model: Skill, as: 'candidate_skills', through: { attributes: [] } }]
});
return res.json(user.candidate_skills || []);
} catch (err) {
console.error('getCandidateSkills error', err);
return res.status(500).json({ error: 'Server error' });
}
}


async function addSkillsToCandidate(req, res) {
try {
const { skillIds } = req.body;
if (!Array.isArray(skillIds)) return res.status(400).json({ error: 'skillIds must be an array' });

const user = await User.findByPk(req.user.id);
if (!user) return res.status(404).json({ error: 'User not found' });

// Add skills to candidate
for (const skillId of skillIds) {
  const skill = await Skill.findByPk(skillId);
  if (skill) {
    await CandidateSkill.findOrCreate({ 
      where: { user_id: req.user.id, skill_id: skillId } 
    });
  }
}

const updatedUser = await User.findByPk(req.user.id, {
  include: [{ model: Skill, as: 'candidate_skills', through: { attributes: [] } }]
});
return res.json(updatedUser.candidate_skills || []);
} catch (err) {
console.error('addSkillsToCandidate error', err);
return res.status(500).json({ error: 'Server error' });
}
}


async function removeSkillFromCandidate(req, res) {
try {
const { skillId } = req.params;
await CandidateSkill.destroy({ 
  where: { user_id: req.user.id, skill_id: skillId } 
});
return res.json({ ok: true });
} catch (err) {
console.error('removeSkillFromCandidate error', err);
return res.status(500).json({ error: 'Server error' });
}
}


module.exports = { listSkills, createSkill, getCandidateSkills, addSkillsToCandidate, removeSkillFromCandidate };