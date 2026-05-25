# Weight Service V2

A modern, modular industrial truck weighing system built with FastAPI, uv, and Python 3.13 for the Gan Shmuel juice factory.

## Overview

This is a complete rewrite of the Weight Service using modern Python technologies and best practices. The service handles industrial truck weighing operations, container weight management, and provides comprehensive APIs for integration with the billing system.

### Key Features

- **Modern Tech Stack**: FastAPI + uv + Python 3.13
- **Modular Architecture**: Clean separation of concerns with services, routers, and models
- **Comprehensive API**: Full OpenAPI/Swagger documentation
- **Type Safety**: Complete Pydantic validation and type hints
- **Database**: SQLAlchemy 2.0 with MySQL and connection pooling
- **Docker Ready**: Multi-stage Docker builds for production deployment
- **Testing**: Comprehensive test suite with pytest
- **Performance**: Async support and optimized database queries

## Business Logic

The service implements the core weighing formula:
```
Bruto = Neto (fruit) + Tara (truck) + sum(Tara (containers))
```

### Weighing Process
1. **Truck enters** → POST /weight (direction=in) → Records gross weight
2. **Truck unloads** containers with fruit
3. **Truck exits** → POST /weight (direction=out) → Records tare weight
4. **System calculates** net fruit weight using container weights

## Quick Start

### Prerequisites
- Python 3.13+
- uv package manager
- Docker and Docker Compose
- MySQL 8.0

### Development Setup

1. **Clone and navigate to service directory**:
   ```bash
   cd weight-service
   ```

2. **Install dependencies with uv**:
   ```bash
   uv sync
   ```

3. **Set up environment**:
   ```bash
   cp .env.template .env
   # Edit .env with your configuration
   ```

4. **Run with Docker Compose**:
   ```bash
   docker-compose up -d
   ```

5. **Access API documentation**:
   - Swagger UI: http://localhost:5001/docs
   - ReDoc: http://localhost:5001/redoc

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/weight` | Record truck weighing operation |
| POST | `/batch-weight` | Upload container weights from file |
| GET | `/weight` | Query weighing records with filtering |
| GET | `/item/{id}` | Get truck/container details |
| GET | `/session/{id}` | Get weighing session information |
| GET | `/unknown` | List containers with unknown weights |
| GET | `/health` | Service health check |

## Project Structure

```
weight-service/
├── src/                   # Main application code
│   ├── main.py            # FastAPI app entry point
│   ├── models/            # Database and Pydantic models
│   ├── routers/           # API endpoint routers
│   ├── services/          # Business logic services
│   └── utils/             # Utility functions
├── tests/                 # Test suite
├── docs/                  # Documentation
├── alembic/              # Database migrations
└── implementation/        # Phase-by-phase implementation guides
```

## Documentation

- **[PRD.md](./PRD.md)**: Complete Product Requirements Document with technical specifications
- **API Documentation**: Available at `/docs` when service is running
- **Development Guide**: Coming soon
- **Deployment Guide**: Coming soon

## Technology Stack

- **FastAPI**: Modern Python web framework
- **SQLAlchemy 2.0**: Python SQL toolkit and ORM
- **Pydantic V2**: Data validation using Python type annotations
- **uv**: Ultra-fast Python package installer
- **MySQL 8.0**: Relational database
- **Docker**: Containerization
- **pytest**: Testing framework

## Development Status

🏗️ **In Development** - This service is currently being built from the ground up based on the comprehensive PRD.

### Next Steps
1. Set up project structure and dependencies
2. Implement database models and migrations
3. Build core API endpoints
4. Add comprehensive testing
5. Set up Docker configuration
6. Performance optimization and deployment

## Fresh Implementation

This service is a complete fresh implementation built from scratch with modern technologies, providing:
- Performance and scalability improvements
- Clean, maintainable code architecture
- Comprehensive API documentation and validation
- Robust error handling and logging
- Enhanced security and input validation

The service maintains full API compatibility for seamless integration with the billing service.

## Contributing

1. Follow the modular architecture defined in PRD.md
2. Write tests for all new functionality
3. Use type hints and Pydantic validation
4. Follow conventional commits
5. Ensure code passes linting and type checking

## License

MIT License - See LICENSE file for details.