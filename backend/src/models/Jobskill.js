const { DataTypes } = require('sequelize');
const { sequelize } = require('../utils/db');


const JobSkill = sequelize.define('JobSkill', {
id: { type: DataTypes.INTEGER.UNSIGNED, primaryKey: true, autoIncrement: true },
job_id: { type: DataTypes.INTEGER.UNSIGNED, allowNull: false },
skill_id: { type: DataTypes.INTEGER.UNSIGNED, allowNull: false }
}, { tableName: 'job_skills' });


module.exports = JobSkill;