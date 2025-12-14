const bcrypt = require('bcrypt');
const jwt = require('jsonwebtoken');
const dotenv = require('dotenv');
const { User } = require('../models');


dotenv.config();


const SALT_ROUNDS = 10;


async function signup(req, res) {
const { email, password, role, first_name, last_name } = req.body;
if (!email || !password) return res.status(400).json({ error: 'Email and password required' });


try {
const existing = await User.findOne({ where: { email } });
if (existing) return res.status(409).json({ error: 'Email already used' });


const hashed = await bcrypt.hash(password, SALT_ROUNDS);
const user = await User.create({ email, password: hashed, role, first_name, last_name });


const token = jwt.sign({ id: user.id, role: user.role }, process.env.JWT_SECRET, { expiresIn: '7d' });
return res.status(201).json({ token, user: { id: user.id, email: user.email, role: user.role } });
} catch (err) {
console.error('Signup error', err);
return res.status(500).json({ error: 'Server error' });
}
}


async function login(req, res) {
const { email, password } = req.body;
if (!email || !password) return res.status(400).json({ error: 'Email and password required' });


try {
const user = await User.findOne({ where: { email } });
if (!user) return res.status(401).json({ error: 'Invalid credentials' });


const match = await bcrypt.compare(password, user.password);
if (!match) return res.status(401).json({ error: 'Invalid credentials' });


const token = jwt.sign({ id: user.id, role: user.role }, process.env.JWT_SECRET, { expiresIn: '7d' });
return res.json({ token, user: { id: user.id, email: user.email, role: user.role } });
} catch (err) {
console.error('Login error', err);
return res.status(500).json({ error: 'Server error' });
}
}


module.exports = { signup, login };