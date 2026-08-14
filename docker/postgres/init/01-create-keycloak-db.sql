-- Creates the keycloak database if it does not already exist.
-- Runs automatically on first postgres container start via docker-entrypoint-initdb.d.
SELECT 'CREATE DATABASE keycloak OWNER fintra'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'keycloak')\gexec
