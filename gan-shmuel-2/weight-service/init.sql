-- Database initialization for Weight Service V2
-- This file will be executed when MySQL container starts

CREATE DATABASE IF NOT EXISTS weight;
USE weight;

-- Grant privileges
GRANT ALL PRIVILEGES ON weight.* TO 'weight_user'@'%';
FLUSH PRIVILEGES;

-- Basic tables will be created by Alembic migrations