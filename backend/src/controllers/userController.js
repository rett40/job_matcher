const { User, Skill } = require('../models');


async function getMe(req, res) {
return res.json(req.currentUser);
}


async function getUserById(req, res) {
const id = req.params.id;
const user = await User.findByPk(id, { attributes: { exclude: ['password'] }, include: [{ model: Skill, as: 'candidate_skills', through: { attributes: [] } }] });
if (!user) return res.status(404).json({ error: 'User not found' });
return res.json(user);
}


async function updateMe(req, res) {
try {
const { first_name, last_name, headline } = req.body;
const user = await User.findByPk(req.user.id);
if (!user) return res.status(404).json({ error: 'User not found' });

await user.update({ first_name, last_name, headline });
return res.json(user);
} catch (err) {
console.error('updateMe error', err);
return res.status(500).json({ error: 'Server error' });
}
}


module.exports = { getMe, getUserById, updateMe };