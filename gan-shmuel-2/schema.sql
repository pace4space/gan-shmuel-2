-- Provider Registration Service Database Schema
-- PostgreSQL

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE candidates (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  company_name VARCHAR(100) NOT NULL,
  contact_email VARCHAR(255) UNIQUE NOT NULL,
  phone VARCHAR(20) NOT NULL,
  products JSONB NOT NULL,
  truck_count INTEGER NOT NULL CHECK (truck_count BETWEEN 1 AND 50),
  capacity_tons_per_day INTEGER NOT NULL CHECK (capacity_tons_per_day BETWEEN 10 AND 1000),
  location VARCHAR(50) NOT NULL,
  description TEXT,
  status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'approved', 'rejected')),
  provider_id VARCHAR(50), -- From billing service after approval
  created_at TIMESTAMP DEFAULT NOW(),
  approved_at TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_candidates_status ON candidates(status);
CREATE INDEX idx_candidates_created_at ON candidates(created_at DESC);
CREATE INDEX idx_candidates_products ON candidates USING gin(products);
CREATE INDEX idx_candidates_location ON candidates(location);