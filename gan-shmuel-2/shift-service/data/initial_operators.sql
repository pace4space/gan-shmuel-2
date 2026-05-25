-- Initial operator seed data for Gan Shmuel Shift Management
-- Create tables first, then insert sample operators

-- Create operators table (matches SQLAlchemy model)
CREATE TABLE IF NOT EXISTS operators (
    id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    role ENUM('WEIGHER', 'SUPERVISOR', 'ADMIN') NOT NULL DEFAULT 'WEIGHER',
    active BOOLEAN NOT NULL DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NULL ON UPDATE CURRENT_TIMESTAMP
);

-- Create shifts table (matches SQLAlchemy model)
CREATE TABLE IF NOT EXISTS shifts (
    id VARCHAR(36) PRIMARY KEY,
    operator_id VARCHAR(20) NOT NULL,
    shift_type ENUM('MORNING', 'AFTERNOON', 'NIGHT') NULL,
    start_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    end_time TIMESTAMP NULL,
    status ENUM('ACTIVE', 'COMPLETED') NOT NULL DEFAULT 'ACTIVE',
    notes TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (operator_id) REFERENCES operators(id)
);

-- Create shift_metrics table (matches SQLAlchemy model)
CREATE TABLE IF NOT EXISTS shift_metrics (
    shift_id VARCHAR(36) PRIMARY KEY,
    transactions_count INT NOT NULL DEFAULT 0,
    total_weight_kg DECIMAL(10,2) NOT NULL DEFAULT 0,
    trucks_processed INT NOT NULL DEFAULT 0,
    errors_count INT NOT NULL DEFAULT 0,
    avg_processing_time_sec INT NOT NULL DEFAULT 0,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (shift_id) REFERENCES shifts(id)
);

-- Insert sample operators for development
INSERT IGNORE INTO operators (id, name, role, active, created_at) VALUES
('OP001', 'David Cohen', 'WEIGHER', true, NOW()),
('OP002', 'Sarah Levy', 'SUPERVISOR', true, NOW()),
('OP003', 'Michael Green', 'WEIGHER', true, NOW()),
('OP004', 'Rachel Ben-David', 'ADMIN', true, NOW()),
('OP005', 'Yossi Mizrahi', 'WEIGHER', true, NOW());

-- Note: These are sample operators for development
-- In production, operators should be added through the API