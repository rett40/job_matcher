const express = require('express');
const router = express.Router();
const { authenticateToken, authorizeRole } = require('../middleware/auth');
const { createJob, listJobs, getJob, updateJob, deleteJob, getMyJobs } = require('../controllers/jobController');


router.get('/', listJobs);
router.get('/my-jobs', authenticateToken, authorizeRole('recruiter'), getMyJobs);
router.get('/:id', getJob);
// recruiter actions
router.post('/', authenticateToken, authorizeRole('recruiter'), createJob);
router.put('/:id', authenticateToken, authorizeRole('recruiter'), updateJob);
router.delete('/:id', authenticateToken, authorizeRole('recruiter'), deleteJob);


module.exports = router;