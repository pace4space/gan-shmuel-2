# Gan Shmuel Industrial Weight Management System

A microservices-based weight management and billing system for juice factory operations.

## Quick Start Guide

### Prerequisites
- Docker & Docker Compose
- Python 3.13+
- Node.js 18+
- uv (Python package manager)

### 1. Build and Start All Services

```bash
# Start all services with databases
docker-compose up -d --build
```

This will start:
- Weight Service (port 5001)
- Billing Service (port 5002)
- Shift Service (port 5003)
- Frontend (port 3000)
- MySQL databases
- Redis cache
- Prometheus (port 9090)
- Grafana (port 3001)

### 2. Environment Configuration

The system supports configuration via `.env` files. Copy the example configuration:

```bash
cp .env.example .env
```

Available environment variables:

```bash
# Database Configuration
MYSQL_ROOT_PASSWORD=root123           # MySQL root password
MYSQL_DATABASE=weight_db              # Default database name
MYSQL_USER=app_user                   # Application database user
MYSQL_PASSWORD=app_password           # Application database password

# Service Configuration
WEIGHT_SERVICE_PORT=5001              # Weight service port
BILLING_SERVICE_PORT=5002             # Billing service port
SHIFT_SERVICE_PORT=5003               # Shift service port
FRONTEND_PORT=3000                    # Frontend port

# Monitoring Configuration
PROMETHEUS_PORT=9090                  # Prometheus metrics port
GRAFANA_PORT=3001                     # Grafana dashboard port

# Redis Configuration (Shift Service)
REDIS_HOST=redis                      # Redis hostname
REDIS_PORT=6379                       # Redis port
REDIS_DB=0                            # Redis database number

# Development Settings
DEBUG=true                            # Enable debug mode
LOG_LEVEL=info                        # Logging level (debug, info, warning, error)
```

All services automatically read these environment variables through Docker Compose, enabling easy configuration management across different deployment environments.

### 3. Populate Test Data

```bash
# Fast mode (default) - Quick data population
docker-compose --profile populate up populate-data

# Realistic mode - Simulates actual factory operations with timing
docker-compose --profile populate run populate-data --realistic
```

### 4. Access the System

- **Frontend**: http://localhost:3000
- **Weight Service API Docs**: http://localhost:5001/docs
- **Billing Service API Docs**: http://localhost:5002/docs
- **Shift Service API Docs**: http://localhost:5003/docs
- **Prometheus Metrics**: http://localhost:9090
- **Grafana Dashboards**: http://localhost:3001 (admin/admin)

## System Architecture

```
Frontend (React) ←→ Weight Service (FastAPI) ←→ MySQL
     ↕                      ↕                   
Billing Service (FastAPI) ←→ MySQL            
     ↕                                         
Shift Service (FastAPI) ←→ MySQL + Redis      
     ↕                      ↕                 
Prometheus ←→ Grafana                         
```

## Core Functionality

- **Weight Management**: Track truck weighing (in/out) with container handling
- **Billing System**: Provider billing with configurable rates
- **Shift Management**: Operator performance tracking and shift handoffs
- **Session-Based Transactions**: Link truck entry/exit for net weight calculation
- **Test Data Population**: Automated test data generation across all services
- **Monitoring & Observability**: Prometheus metrics and Grafana dashboards

## Business Logic

**Weight Calculation**: `Gross Weight = Net Fruit + Truck Tare + Container Tare`

**Billing**: `Payment = Net Weight × Provider Rate`

## Development

Each service includes its own development setup and testing commands. See individual service README files for detailed development instructions.

## File Structure

- `weight-service/` - FastAPI service for weighing operations
- `billing-service/` - FastAPI service for billing and rates
- `shift-service/` - FastAPI service for operator shift management
- `frontend/` - React TypeScript frontend
- `populate-data/` - Python service for test data population