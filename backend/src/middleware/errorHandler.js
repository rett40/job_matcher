/**
 * Middleware de gestion d'erreurs centralisée
 */
function errorHandler(err, req, res, next) {
  console.error('❌ Error:', err);

  // Erreur de validation
  if (err.name === 'ValidationError') {
    return res.status(400).json({
      error: 'Validation Error',
      message: err.message,
      details: err.errors
    });
  }

  // Erreur Sequelize
  if (err.name === 'SequelizeValidationError') {
    return res.status(400).json({
      error: 'Database Validation Error',
      message: err.message,
      details: err.errors?.map(e => ({
        field: e.path,
        message: e.message
      }))
    });
  }

  // Erreur JWT
  if (err.name === 'JsonWebTokenError') {
    return res.status(401).json({
      error: 'Invalid Token',
      message: 'Authentication token is invalid'
    });
  }

  // Erreur ML Service
  if (err.message && err.message.includes('ML Service')) {
    return res.status(503).json({
      error: 'ML Service Unavailable',
      message: err.message,
      suggestion: 'The ML analysis service is currently unavailable. Your application was saved but analysis will be performed later.'
    });
  }

  // Erreur par défaut
  const statusCode = err.statusCode || err.status || 500;
  const message = err.message || 'Internal Server Error';

  res.status(statusCode).json({
    error: message,
    ...(process.env.NODE_ENV === 'development' && { stack: err.stack })
  });
}

module.exports = errorHandler;

