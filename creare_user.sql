-- 1. Creare bază de date
CREATE DATABASE magazin_snowboard_db;

-- 2. Creare utilizator pentru aplicația Django
CREATE USER django_user WITH PASSWORD 'parola123';

-- 3. Setare parametri recomandați de Django
ALTER ROLE django_user SET client_encoding TO 'utf8';
ALTER ROLE django_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE django_user SET timezone TO 'UTC';

-- 4. Acordare drepturi
GRANT ALL PRIVILEGES ON DATABASE magazin_snowboard_db TO django_user;

-- 5. Conectare și acordare drepturi pe schema public
\c magazin_snowboard_db
GRANT ALL ON SCHEMA public TO django_user;