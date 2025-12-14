const jwt = require('jsonwebtoken');
const dotenv = require('dotenv');
const { User } = require('../models');


dotenv.config();


async function authenticateToken(req, res, next) {
const authHeader = req.headers['authorization'];
const token = authHeader && authHeader.split(' ')[1];
if (!token) return res.status(401).json({ error: 'Token missing' });


try {
const payload = jwt.verify(token, process.env.JWT_SECRET);
req.user = { id: payload.id, role: payload.role };
req.currentUser = await User.findByPk(payload.id, { attributes: { exclude: ['password'] } });
next();
} catch (err) {
console.error('Auth error', err);
return res.status(403).json({ error: 'Invalid token' });
}
}


function authorizeRole(role) {
return (req, res, next) => {
if (!req.user) return res.status(401).json({ error: 'Unauthorized' });
if (req.user.role !== role) return res.status(403).json({ error: 'Forbidden' });
next();
};
}


module.exports = { authenticateToken, authorizeRole };