-- Crear usuario si no existe
DO
$$
BEGIN
   IF NOT EXISTS (
      SELECT FROM pg_catalog.pg_roles WHERE rolname = 'auth_user'
   ) THEN
      CREATE ROLE auth_user LOGIN PASSWORD 'auth_secure_password_123';
   END IF;
END
$$;

-- Crear base de datos si no existe
DO
$$
BEGIN
   IF NOT EXISTS (
      SELECT FROM pg_database WHERE datname = 'auth_db'
   ) THEN
      CREATE DATABASE auth_db OWNER auth_user;
   END IF;
END
$$;

GRANT ALL PRIVILEGES ON DATABASE auth_db TO auth_user;
