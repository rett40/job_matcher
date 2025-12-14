const { DataTypes } = require('sequelize');
const { sequelize } = require('../utils/db');


const CandidateSkill = sequelize.define('CandidateSkill', {
id: { type: DataTypes.INTEGER.UNSIGNED, primaryKey: true, autoIncrement: true },
user_id: { type: DataTypes.INTEGER.UNSIGNED, allowNull: false },
skill_id: { type: DataTypes.INTEGER.UNSIGNED, allowNull: false }
}, { tableName: 'candidate_skills' });


module.exports = CandidateSkill;