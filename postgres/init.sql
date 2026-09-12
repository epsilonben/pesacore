-- Initialisation de la base de données Pont Bascule
-- Ce script est exécuté au premier démarrage du conteneur PostgreSQL

-- Création des extensions nécessaires
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";
CREATE EXTENSION IF NOT EXISTS "btree_gin";

-- Création des schémas
CREATE SCHEMA IF NOT EXISTS pont_bascule;
CREATE SCHEMA IF NOT EXISTS audit;

-- Configuration des paramètres
ALTER SYSTEM SET shared_preload_libraries = 'pg_stat_statements';
ALTER SYSTEM SET pg_stat_statements.track = 'all';
ALTER SYSTEM SET pg_stat_statements.track_utility = 'on';

-- Création des utilisateurs de base (à modifier selon vos besoins)
-- CREATE USER pont_bascule_user WITH PASSWORD 'your_secure_password';
-- GRANT ALL PRIVILEGES ON DATABASE pont_bascule TO pont_bascule_user;
-- GRANT ALL PRIVILEGES ON SCHEMA pont_bascule TO pont_bascule_user;

-- Tables de base pour le système
CREATE TABLE IF NOT EXISTS pont_bascule.system_info (
    id SERIAL PRIMARY KEY,
    version VARCHAR(20) NOT NULL,
    deployment_date TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    environment VARCHAR(50) NOT NULL,
    api_endpoint VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Insertion des informations système de base
INSERT INTO pont_bascule.system_info (version, environment, api_endpoint) 
VALUES ('2.1.0', 'development', 'https://api.local.ci/api/v1')
ON CONFLICT DO NOTHING;

-- Fonction pour mettre à jour le timestamp
CREATE OR REPLACE FUNCTION pont_bascule.update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Création des index de base
CREATE INDEX IF NOT EXISTS idx_system_info_environment ON pont_bascule.system_info(environment);
CREATE INDEX IF NOT EXISTS idx_system_info_version ON pont_bascule.system_info(version);

-- Configuration des permissions
GRANT USAGE ON SCHEMA pont_bascule TO PUBLIC;
GRANT SELECT ON ALL TABLES IN SCHEMA pont_bascule TO PUBLIC;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA pont_bascule TO PUBLIC;

-- Vérification de la configuration
SELECT 'Database initialized successfully' as status;
