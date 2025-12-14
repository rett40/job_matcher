const { Sequelize } = require('sequelize');
const dotenv = require('dotenv');

dotenv.config();

// Valeurs par défaut si les variables d'environnement ne sont pas définies
const dbConfig = {
  database: process.env.DB_NAME || 'smart_job_matcher',
  username: process.env.DB_USER || 'root',
  password: process.env.DB_PASS || 'kachkha40',
  host: process.env.DB_HOST || 'localhost',
  port: process.env.DB_PORT || 3306,
  dialect: 'mysql',
  logging: process.env.NODE_ENV === 'development' ? console.log : false,
  define: {
    timestamps: true,
    underscored: true,
  },
};

const sequelize = new Sequelize(
  dbConfig.database,
  dbConfig.username,
  dbConfig.password,
  {
    host: dbConfig.host,
    port: dbConfig.port,
    dialect: dbConfig.dialect,
    logging: dbConfig.logging,
    define: dbConfig.define,
  }
);

module.exports = { sequelize };