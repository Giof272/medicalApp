-- Crear usuario del servicio scheduling
DO
$$
BEGIN
   IF NOT EXISTS (
      SELECT FROM pg_catalog.pg_roles WHERE rolname = 'scheduling_user'
   ) THEN
      CREATE ROLE scheduling_user LOGIN PASSWORD 'scheduling_secure_password_456';
   END IF;
END
$$;

-- Crear base de datos si no existe
DO
$$
BEGIN
   IF NOT EXISTS (
      SELECT FROM pg_database WHERE datname = 'scheduling_db'
   ) THEN
      CREATE DATABASE scheduling_db OWNER scheduling_user;
   END IF;
END
$$;

GRANT ALL PRIVILEGES ON DATABASE scheduling_db TO scheduling_user;
