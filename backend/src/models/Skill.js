const { DataTypes } = require('sequelize');
const { sequelize } = require('../utils/db');


const Skill = sequelize.define('Skill', {
id: { type: DataTypes.INTEGER.UNSIGNED, primaryKey: true, autoIncrement: true },
name: { type: DataTypes.STRING(150), allowNull: false, unique: true }
}, { tableName: 'skills' });


module.exports = Skill;