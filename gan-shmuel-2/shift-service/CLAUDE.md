# Shift Service - CLAUDE.md

FastAPI service for operator shift management and performance tracking.

## Development Setup

```bash
# Install dependencies with dev group
uv sync --dev

# Run development server
uv run uvicorn src.main:app --reload --port 5003

# API Documentation available at: http://localhost:5003/docs
```

## Testing

```bash
# Run all tests
uv run pytest tests/ -v

# Run with coverage
uv run pytest tests/ -v --cov=src --cov-report=html
```

## Code Quality

```bash
# Format code
uv run black src tests

# Sort imports
uv run isort src tests

# Lint code
uv run flake8 src tests

# Type checking
uv run mypy src
```

## Docker

```bash
# Start with database and Redis
docker-compose up -d
```

## Core Business Logic

### Shift Management Logic
- **Operator Tracking**: Associates weighing operations with specific operators
- **Performance Metrics**: Real-time calculation of throughput, processing times, and error rates
- **Shift Handoffs**: Comprehensive reports for seamless operator transitions
- **Redis Caching**: Current shift state cached for fast lookups

### Operator Management
- Role-based access with weigher, supervisor, and admin permissions
- Real-time performance tracking and analytics
- Shift transition management

## Architecture

### Repository Pattern
- `src/routers/` - FastAPI route handlers
- `src/services/` - Business logic and orchestration
- `src/models/repositories.py` - Data access layer with repository pattern
- `src/models/schemas.py` - Pydantic models for validation
- Custom exception handling with proper HTTP status codes

### Database Design
- MySQL with SQLAlchemy
- Tracks operators, shifts, and performance metrics
- Redis caching for optimal performance
- Session-based data storage with fast retrieval

### Caching Strategy
- **Redis Cache**: Current shift state cached for fast lookups
- **Performance Optimization**: Real-time metrics calculation with caching
- **Data Consistency**: Cache invalidation strategies for data accuracy

## Key Features

### Performance Tracking
- Real-time throughput calculation
- Processing time analysis
- Error rate monitoring
- Operator efficiency metrics

### API Endpoints
- `/shifts` - Shift management operations
- `/operators` - Operator CRUD and performance tracking
- `/health` - Health check endpoint
- `/metrics` - Prometheus metrics

## Integration Points

### External Service Communication
Fetches data from Weight Service:
- `GET /weight?from={date}&to={date}` - Fetch transactions for metrics calculation

### Frontend Integration
Provides shift and operator data to frontend via REST API endpoints.

## Important Implementation Notes

- **Shift Performance**: Real-time metrics calculation with Redis caching for optimal performance
- **Operator Management**: Role-based access with weigher, supervisor, and admin permissions
- **Redis Caching**: Current shift state cached for fast lookups
- **Performance Metrics**: Real-time calculation of throughput, processing times, and error rates
- **Shift Handoffs**: Comprehensive reports for seamless operator transitions
- **Prometheus Metrics**: Exposes `/metrics` endpoint for monitoring
- **Health Checks**: `/health` endpoint for service monitoring
- **Date Range Filtering**: Efficient querying with `from`/`to` timestamp parameters

## Service Details
- **Port**: 5003
- **Database**: MySQL (port 3308)
- **Cache**: Redis (port 6379)
- **API Documentation**: `/docs`
- **Metrics**: `/metrics`