const express = require('express');
const router = express.Router();
const { listSkills, createSkill, getCandidateSkills, addSkillsToCandidate, removeSkillFromCandidate } = require('../controllers/skillController');
const { authenticateToken, authorizeRole } = require('../middleware/auth');


router.get('/', listSkills);
router.post('/', authenticateToken, createSkill);
// candidate skills endpoints
router.get('/candidate', authenticateToken, authorizeRole('candidate'), getCandidateSkills);
router.post('/candidate', authenticateToken, authorizeRole('candidate'), addSkillsToCandidate);
router.delete('/candidate/:skillId', authenticateToken, authorizeRole('candidate'), removeSkillFromCandidate);


module.exports = router;