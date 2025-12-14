const express = require('express');
const router = express.Router();
const { authenticateToken } = require('../middleware/auth');
const { getMe, getUserById, updateMe } = require('../controllers/userController');


router.get('/me', authenticateToken, getMe);
router.put('/me', authenticateToken, updateMe);
router.get('/:id', getUserById);


module.exports = router;