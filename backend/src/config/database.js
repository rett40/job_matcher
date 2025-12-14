// src/config/database.js
const mysql = require('mysql2');

// Configuration de la base de données
const db = mysql.createConnection({
  host: 'localhost',
  user: 'root',       // ton utilisateur MySQL
  password: 'kachkha40',   // ton mot de passe MySQL
  database: 'smart_job_matcher', // nom de ta base
  multipleStatements: true
});

// Connexion
db.connect((err) => {
  if (err) {
    console.error('Erreur de connexion à la base de données:', err);
    process.exit(1); // arrête l'app si la DB n'est pas connectée
  }
  console.log('Connecté à la base de données MySQL!');
});

module.exports = db;
