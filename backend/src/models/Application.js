// backend/src/models/Application.js
const { DataTypes, Model } = require('sequelize');
const { sequelize } = require('../utils/db'); // Assure-toi que ton instance Sequelize est exportée ici
const User = require('./User');
const Job = require('./Job');

class Application extends Model {}

Application.init({
  id: {
    type: DataTypes.INTEGER.UNSIGNED,
    primaryKey: true,
    autoIncrement: true
  },
  job_id: {
    type: DataTypes.INTEGER.UNSIGNED,
    allowNull: false
  },
  candidate_id: {
    type: DataTypes.INTEGER.UNSIGNED,
    allowNull: false
  },
  full_name: {
    type: DataTypes.STRING,
    allowNull: false
  },
  email: {
    type: DataTypes.STRING,
    allowNull: false,
    validate: { isEmail: true }
  },
  cover_letter: {
    type: DataTypes.TEXT,
    allowNull: true
  },
  cv_url: {
    type: DataTypes.STRING,
    allowNull: false
  },
  status: {
    type: DataTypes.ENUM('pending','preselected','interview', 'accepted', 'rejected'),
    allowNull: false,
    defaultValue: 'pending'
  },
  match_score: {
    type: DataTypes.DECIMAL(5, 2),
    allowNull: true,
    defaultValue: null,
    comment: 'Score de compatibilité en pourcentage (0-100)'
  },
  matched_skills: {
    type: DataTypes.JSON,
    allowNull: true,
    defaultValue: null
  },
  missing_skills: {
    type: DataTypes.JSON,
    allowNull: true,
    defaultValue: null
  },
  cv_skills: {
    type: DataTypes.JSON,
    allowNull: true,
    defaultValue: null
  },
  ml_analysis: {
    type: DataTypes.TEXT,
    allowNull: true,
    defaultValue: null,
    comment: 'JSON string containing detailed ML analysis results'
  }
}, {
  sequelize,
  modelName: 'Application',
  tableName: 'applications',
  timestamps: true // createdAt et updatedAt
});

// Associations
User.hasMany(Application, { foreignKey: 'candidate_id', as: 'applications' });
Application.belongsTo(User, { foreignKey: 'candidate_id', as: 'candidate' });

Job.hasMany(Application, { foreignKey: 'job_id', as: 'applications' });
Application.belongsTo(Job, { foreignKey: 'job_id', as: 'job' });

module.exports = Application;
