# Weight Service - CLAUDE.md

FastAPI service handling truck weighing operations and session management.

## Development Setup

```bash
# Install dependencies (includes dev dependencies)
uv sync

# Run development server
uv run uvicorn src.main:app --reload --port 5001

# API Documentation available at: http://localhost:5001/docs
```

## Testing

```bash
# Run all tests
uv run pytest tests/ -v

# Run specific test file
uv run pytest tests/test_weight_api.py -v

# Run with coverage
uv run pytest tests/ -v --cov=src

# HTML coverage report
uv run pytest tests/ -v --cov=src --cov-report=html
```

## Code Quality

```bash
# Lint code
uv run ruff check src/

# Format code
uv run ruff format src/

# Type checking
uv run mypy src/
```

## Database Operations

```bash
# Apply migrations
alembic upgrade head

# Create new migration
alembic revision --autogenerate -m "description"
```

## Docker

```bash
# Start with database
docker-compose up -d
```

## Core Business Logic

### Weight Calculation Formula
```
Bruto (Gross Weight) = Neto (Net Fruit) + Truck Tara + Σ(Container Tara)
```

### Weighing Process Flow (Session-Based)
1. **Truck enters** → POST /weight (direction=in) → Records gross weight, creates session
2. **Truck unloads** containers with fruit  
3. **Truck exits** → POST /weight (direction=out) → Records tare weight, calculates net fruit
4. **System calculates** net fruit weight using container weights and links transactions via session ID

## Architecture

### Repository Pattern
- `src/routers/` - FastAPI route handlers
- `src/services/` - Business logic and orchestration
- `src/models/repositories.py` - Data access layer with repository pattern
- `src/models/schemas.py` - Pydantic models for validation
- Custom exception handling with proper HTTP status codes

### Database Design
- Uses SQLAlchemy 2.0 with Alembic migrations
- Stores weighing transactions and container weights
- Session-based transaction linking for IN/OUT weighing pairs

## Key Features

### File Processing
- **Container Weights**: Batch upload via CSV/JSON files in `/in` directory
- **Error Handling**: Unknown containers tracked and reported

### API Endpoints
- `/weight` - Main weighing endpoint
- `/batch` - Batch operations
- `/query` - Data queries
- `/health` - Health check endpoint
- `/metrics` - Prometheus metrics

## Integration Points

### External Service Communication
Provides weighing data to:
- **Billing Service**: GET `/weight?from={date}&to={date}` for transaction fetching
- **Shift Service**: GET `/weight?from={date}&to={date}` for metrics calculation
- **Frontend**: All weight-related operations

## Important Implementation Notes

- **Session Management**: Weight transactions linked by session IDs for IN/OUT pairs
- **Force Mode**: Supports bypassing business rules with `force: true`
- **Unknown Container Tracking**: System identifies and reports containers without tara weights
- **Prometheus Metrics**: Exposes `/metrics` endpoint for monitoring
- **Health Checks**: `/health` endpoint for service monitoring
- **Date Range Filtering**: Efficient querying with `from`/`to` timestamp parameters

## Service Details
- **Port**: 5001
- **Database**: MySQL (port 3306)
- **API Documentation**: `/docs`
- **Metrics**: `/metrics`