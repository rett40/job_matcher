-- Migration pour corriger le type de la colonne match_score
-- DECIMAL(3,2) ne peut stocker que 0.00 à 9.99
-- DECIMAL(5,2) peut stocker 0.00 à 999.99 (suffisant pour les pourcentages 0-100)

ALTER TABLE applications 
MODIFY COLUMN match_score DECIMAL(5, 2) NULL 
COMMENT 'Score de compatibilité en pourcentage (0-100)';

