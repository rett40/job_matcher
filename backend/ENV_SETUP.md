# Configuration de l'environnement

## Créer le fichier .env

Créez un fichier `.env` à la racine du dossier `backend` avec le contenu suivant :

```env
# Configuration de la base de données
DB_HOST=localhost
DB_PORT=3306
DB_NAME=smart_job_matcher
DB_USER=root
DB_PASS=kachkha40

# Configuration du serveur
PORT=4000
NODE_ENV=development

# Configuration JWT
JWT_SECRET=your-secret-key-change-in-production

# Configuration CORS
FRONTEND_URL=http://localhost:3000

# Configuration ML Service
ML_API_URL=http://localhost:8000
ML_API_TIMEOUT=30000
BACKEND_URL=http://localhost:4000
```

## Instructions

1. Créez le fichier `.env` dans le dossier `backend`
2. Copiez le contenu ci-dessus dans le fichier
3. Ajustez les valeurs selon votre configuration :
   - `DB_PASS` : votre mot de passe MySQL
   - `JWT_SECRET` : une clé secrète pour JWT (changez-la en production)
   - `ML_API_URL` : l'URL de votre service ML (par défaut: http://localhost:8000)

## Note

Si le fichier `.env` n'existe pas, le système utilisera les valeurs par défaut définies dans `src/utils/db.js`.

