/**
 * Service pour communiquer avec l'API ML Python
 */
const axios = require('axios');
const path = require('path');
const fs = require('fs');

const ML_API_URL = process.env.ML_API_URL || 'http://localhost:8000';
const ML_API_TIMEOUT = parseInt(process.env.ML_API_TIMEOUT || '30000', 10);

class MLService {
  constructor() {
    this.client = axios.create({
      baseURL: ML_API_URL,
      timeout: ML_API_TIMEOUT,
      headers: {
        'Content-Type': 'application/json'
      }
    });
  }

  /**
   * Vérifie si le service ML est disponible
   */
  async healthCheck() {
    try {
      const response = await this.client.get('/health');
      return response.data.status === 'healthy';
    } catch (error) {
      console.error('ML Service health check failed:', error.message);
      return false;
    }
  }

  /**
   * Analyse un CV de manière synchrone
   * @param {string} cvPath - Chemin absolu vers le fichier CV
   * @param {Object} jobData - Données de l'offre d'emploi
   * @returns {Promise<Object>} Résultats de l'analyse
   */
  async analyzeCVSync(cvPath, jobData) {
    try {
      // Convertir le chemin local en URL accessible
      const cvUrl = this.getCVUrl(cvPath);
      
      const requestData = {
        cv_url: cvUrl,
        job: {
          description: jobData.description || '',
          skills: jobData.skills || [],
          min_experience: jobData.min_experience || 0,
          critical_skills: jobData.critical_skills || []
        }
      };

      console.log('📤 Sending ML request:', {
        cv_url: cvUrl,
        job_description_length: jobData.description?.length || 0,
        skills_count: jobData.skills?.length || 0
      });

      const response = await this.client.post('/analyze', requestData);
      
      console.log('📥 ML Response received:', {
        match_score: response.data.match_score,
        matched_skills_count: response.data.matched_skills?.length || 0,
        missing_skills_count: response.data.missing_skills?.length || 0
      });

      return this.formatMLResponse(response.data);
    } catch (error) {
      console.error('ML Service analyzeCVSync error:', error.message);
      
      if (error.response) {
        console.error('ML API Error details:', error.response.data);
        throw new Error(`ML API Error: ${error.response.data.detail || error.response.statusText}`);
      } else if (error.request) {
        throw new Error('ML Service is not reachable. Please check if the service is running.');
      } else {
        throw new Error(`ML Service error: ${error.message}`);
      }
    }
  }

  /**
   * Analyse un CV de manière asynchrone
   * @param {string} cvPath - Chemin absolu vers le fichier CV
   * @param {Object} jobData - Données de l'offre d'emploi
   * @returns {Promise<Object>} Task ID et statut
   */
  async analyzeCVAsync(cvPath, jobData) {
    try {
      const cvUrl = this.getCVUrl(cvPath);
      
      const requestData = {
        cv_url: cvUrl,
        job: {
          description: jobData.description || '',
          skills: jobData.skills || [],
          min_experience: jobData.min_experience || 0,
          critical_skills: jobData.critical_skills || []
        }
      };

      const response = await this.client.post('/analyze/async', requestData);
      return {
        task_id: response.data.task_id,
        status: response.data.status,
        message: response.data.message
      };
    } catch (error) {
      console.error('ML Service analyzeCVAsync error:', error.message);
      throw new Error(`ML Service error: ${error.message}`);
    }
  }

  /**
   * Récupère le statut d'une tâche asynchrone
   * @param {string} taskId - ID de la tâche
   * @returns {Promise<Object>} Statut et résultats de la tâche
   */
  async getTaskStatus(taskId) {
    try {
      const response = await this.client.get(`/tasks/${taskId}`);
      return response.data;
    } catch (error) {
      console.error('ML Service getTaskStatus error:', error.message);
      throw new Error(`ML Service error: ${error.message}`);
    }
  }

  /**
   * Convertit un chemin local en URL accessible
   * @param {string} cvPath - Chemin du fichier
   * @returns {string} URL accessible
   */
  getCVUrl(cvPath) {
    // Si c'est déjà une URL, la retourner telle quelle
    if (cvPath.startsWith('http://') || cvPath.startsWith('https://')) {
      return cvPath;
    }

    // Si c'est un chemin relatif, le convertir en chemin absolu
    if (!path.isAbsolute(cvPath)) {
      // Si le chemin commence par ../, on part du répertoire backend
      if (cvPath.startsWith('..')) {
        cvPath = path.resolve(__dirname, cvPath);
      } else {
        cvPath = path.join(process.cwd(), cvPath);
      }
    }

    // Normaliser le chemin pour Windows
    cvPath = path.normalize(cvPath);

    // Vérifier que le fichier existe
    if (!fs.existsSync(cvPath)) {
      throw new Error(`CV file not found: ${cvPath}`);
    }

    // Utiliser une URL HTTP pour que l'API Python puisse accéder au fichier
    // Même en développement, cela fonctionne si le backend sert les fichiers statiques
    const BACKEND_URL = process.env.BACKEND_URL || 'http://localhost:4000';
    const filename = path.basename(cvPath);
    
    // Extraire le chemin relatif depuis le dossier uploads
    const uploadsIndex = cvPath.indexOf('uploads');
    if (uploadsIndex !== -1) {
      const relativePath = cvPath.substring(uploadsIndex).replace(/\\/g, '/');
      return `${BACKEND_URL}/${relativePath}`;
    }
    
    // Si on ne trouve pas "uploads" dans le chemin, utiliser le nom de fichier
    // et supposer qu'il est dans uploads/cv/
    return `${BACKEND_URL}/uploads/cv/${filename}`;
  }

  /**
   * Formate la réponse ML pour correspondre au format attendu par le backend
   * @param {Object} mlResponse - Réponse brute de l'API ML
   * @returns {Object} Réponse formatée
   */
  formatMLResponse(mlResponse) {
    return {
      match_score: parseFloat(mlResponse.match_score || 0),
      matched_skills: mlResponse.matched_skills || [],
      missing_skills: mlResponse.missing_skills || [],
      cv_skills: mlResponse.cv_skills || [],
      total_experience_years: mlResponse.total_experience_years || 0,
      education_match: mlResponse.education_match || {},
      experience_match: mlResponse.experience_match || {},
      analysis: mlResponse.analysis || {},
      cv_data: mlResponse.cv_data || {},
      job_requirements: mlResponse.job_requirements || {}
    };
  }
}

// Export singleton instance
module.exports = new MLService();

