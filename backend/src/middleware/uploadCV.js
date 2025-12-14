// backend/src/middleware/uploadCV.js
const multer = require("multer");
const path = require("path");

// Stockage
const storage = multer.diskStorage({
  destination: (req, file, cb) => {
    cb(null, "uploads/cv"); // crée ce dossier s'il n'existe pas
  },
  filename: (req, file, cb) => {
    const unique = Date.now() + "-" + Math.round(Math.random() * 1e9);
    const ext = path.extname(file.originalname);
    cb(null, "cv-" + unique + ext);
  },
});

// Filtrer uniquement PDF
const fileFilter = (req, file, cb) => {
  if (file.mimetype === "application/pdf") {
    cb(null, true);
  } else {
    cb(new Error("Only PDF files are allowed!"), false);
  }
};

const uploadCV = multer({
  storage,
  limits: { fileSize: 5 * 1024 * 1024 }, // 5MB
  fileFilter,
});

module.exports = uploadCV;
