const express = require('express');
const cors = require('cors');
const morgan = require('morgan');
const dotenv = require('dotenv');
const path = require('path');


dotenv.config();


const authRoutes = require('./routes/auth');
const userRoutes = require('./routes/users');
const jobRoutes = require('./routes/jobs');
const skillRoutes = require('./routes/skills');
const applicationRoutes = require('./routes/applications');


const app = express();
app.use(cors({
  origin: process.env.FRONTEND_URL || 'http://localhost:3000',
  credentials: true
}));
app.use(express.json());
app.use(morgan('dev'));


app.get('/', (req, res) => res.json({ ok: true, message: 'Smart Job Matcher API' }));


app.use('/api/auth', authRoutes);
app.use('/api/users', userRoutes);
app.use('/api/jobs', jobRoutes);
app.use('/api/skills', skillRoutes);
app.use('/api/applications', applicationRoutes);
app.use('/uploads', express.static(path.join(__dirname, '../uploads')));

// Error handling middleware (doit être en dernier)
const errorHandler = require('./middleware/errorHandler');
app.use(errorHandler);

module.exports = app;