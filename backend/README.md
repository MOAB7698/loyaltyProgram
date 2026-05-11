# Customer Loyalty Club SaaS - Backend

A comprehensive FastAPI backend for customer loyalty management platform with PostgreSQL, Redis, and Celery.

## Features

- **Authentication & Authorization**: JWT-based auth with role-based permissions
- **Customer Management**: CRUD operations with advanced search and filtering
- **Purchase Management**: Transaction recording with automatic point calculation
- **Loyalty Points Engine**: Dynamic rules-based point system with tier management
- **Dashboard Analytics**: Real-time KPIs, charts, and customer insights
- **Notifications**: SMS integration with automated notifications
- **Audit Logging**: Complete audit trail for compliance

## Tech Stack

- **FastAPI**: Modern Python web framework
- **SQLAlchemy**: ORM for database operations
- **PostgreSQL**: Primary database
- **Redis**: Caching and session storage
- **Celery**: Background task processing
- **Alembic**: Database migrations
- **Pydantic**: Data validation

## Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Redis 7+

### Installation

1. Clone the repository
2. Create virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. Run database migrations:
   ```bash
   alembic upgrade head
   ```

6. Start the application:
   ```bash
   uvicorn main:app --reload
   ```

### Using Docker

```bash
docker-compose up --build
```

## API Documentation

Once running, visit `http://localhost:8000/docs` for interactive API documentation.

## Project Structure

```
backend/
├── app/
│   ├── api/v1/           # API endpoints
│   ├── core/             # Configuration and utilities
│   ├── models/           # SQLAlchemy models
│   ├── schemas/          # Pydantic schemas
│   ├── services/         # Business logic
│   ├── repositories/     # Data access layer
│   └── tasks.py          # Celery tasks
├── alembic/              # Database migrations
├── main.py               # Application entry point
├── requirements.txt      # Python dependencies
├── Dockerfile            # Docker configuration
├── docker-compose.yml    # Development environment
└── .env.example          # Environment template
```

## Key Components

### Authentication
- JWT tokens with refresh mechanism
- Role-based access control (Super Admin, Business Owner, Staff)
- Password hashing with bcrypt

### Customer Management
- Soft delete functionality
- Advanced search with filters
- Customer types and tagging
- Profile analytics

### Loyalty System
- Configurable point rules
- Automatic tier assignment
- Point transaction ledger
- Rule-based calculations

### Notifications
- SMS provider abstraction
- Automated event notifications
- Background processing with Celery

## Database Schema

See `docs/database_schema.md` for detailed schema information.

## Development

### Running Tests
```bash
pytest
```

### Code Formatting
```bash
black .
isort .
```

### Linting
```bash
flake8
```

## Deployment

### Production Checklist
- Set `DEBUG=false`
- Use strong `SECRET_KEY`
- Configure production database
- Set up Redis cluster
- Configure Celery workers
- Enable HTTPS
- Set up monitoring and logging

### Environment Variables
See `.env.example` for all required configuration options.

## Contributing

1. Follow the existing code style
2. Add tests for new features
3. Update documentation
4. Create migration files for schema changes

## License

This project is licensed under the MIT License.