# Shift Management Service

Operator shift tracking and performance metrics for the Gan Shmuel Industrial Weight Management System.

## Features

- **Operator Management**: Track weighing operators with roles and permissions
- **Shift Operations**: Start/end shifts with automatic metrics calculation
- **Performance Metrics**: Real-time shift performance and throughput tracking
- **Shift Handoffs**: Comprehensive handoff reports between shifts
- **Integration**: Seamless integration with Weight and Billing services

## Quick Start

### Development Setup

1. **Install dependencies**:
   ```bash
   cd shift-service/
   uv sync --dev
   ```

2. **Start services with Docker**:
   ```bash
   docker-compose up -d
   ```

3. **Run development server**:
   ```bash
   uv run uvicorn src.main:app --reload --port 5003
   ```

### API Endpoints

#### Core APIs

1. **POST /shifts** - Start/End Shifts
   ```bash
   # Start shift
   curl -X POST http://localhost:5003/shifts \
     -H "Content-Type: application/json" \
     -d '{"action": "start", "operator_id": "OP001", "shift_type": "morning"}'
   
   # End shift
   curl -X POST http://localhost:5003/shifts \
     -H "Content-Type: application/json" \
     -d '{"action": "end", "operator_id": "OP001", "notes": "Completed 45 transactions"}'
   ```

2. **GET /shifts/current** - Current Shift Status
   ```bash
   curl http://localhost:5003/shifts/current
   ```

3. **GET /shifts/handoff** - Shift Handoff Report
   ```bash
   curl http://localhost:5003/shifts/handoff
   ```

#### Operator Management

- **GET /operators** - List all operators
- **POST /operators** - Create new operator
- **GET /operators/{id}** - Get operator details
- **PATCH /operators/{id}** - Update operator

### Sample Data

The service includes sample operators:
- `OP001` - David Cohen (weigher)
- `OP002` - Sarah Levy (supervisor)  
- `OP003` - Michael Green (weigher)
- `OP004` - Rachel Ben-David (admin)
- `OP005` - Yossi Mizrahi (weigher)

## Architecture

### Data Models

- **Operators**: ID, name, role (weigher/supervisor/admin), active status
- **Shifts**: Session tracking with start/end times, operator assignment
- **Metrics**: Performance calculations (throughput, processing times, errors)

### Integration Points

- **Weight Service**: Queries transaction data for metrics calculation
- **Billing Service**: Future integration for shift-based billing
- **Redis**: Caches current shift state for fast lookups

### Technology Stack

- **FastAPI**: REST API framework
- **SQLAlchemy**: Database ORM with MySQL
- **Redis**: In-memory caching
- **Pydantic**: Data validation and serialization
- **Docker**: Containerized deployment

## Business Value

- **Accountability**: Track which operator handled each transaction
- **Performance**: Measure efficiency and identify improvement opportunities  
- **Continuity**: Seamless shift handoffs with complete context
- **Compliance**: Audit trail for industrial operations

## Development Commands

```bash
# Code quality
uv run black src tests
uv run isort src tests  
uv run flake8 src tests
uv run mypy src

# Testing
uv run pytest tests/ -v
uv run pytest tests/ -v --cov=src --cov-report=html

# Docker
docker-compose up -d          # Start with database
docker-compose logs -f        # Follow logs
docker-compose down           # Stop services
```

## Configuration

Copy `.env.example` to `.env` and adjust settings:

- `DATABASE_URL`: MySQL connection string
- `REDIS_URL`: Redis connection
- `WEIGHT_SERVICE_URL`: Weight service endpoint
- `BILLING_SERVICE_URL`: Billing service endpoint

## API Documentation

Visit `http://localhost:5003/docs` for interactive API documentation.