const { DataTypes } = require('sequelize');
const { sequelize } = require('../utils/db');
const Job = sequelize.define('Job', {
id: { type: DataTypes.INTEGER.UNSIGNED, primaryKey: true, autoIncrement: true },
title: { type: DataTypes.STRING(255), allowNull: false },
description: { type: DataTypes.TEXT, allowNull: true },
location: { type: DataTypes.STRING(255), allowNull: true },
company: { type: DataTypes.STRING(255), allowNull: true },
min_experience: { type: DataTypes.INTEGER, allowNull: true },
max_experience: { type: DataTypes.INTEGER, allowNull: true },
recruiter_id: { type: DataTypes.INTEGER.UNSIGNED, allowNull: false }
}, { tableName: 'jobs' });


module.exports = Job;