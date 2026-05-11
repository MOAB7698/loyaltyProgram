# Customer Loyalty Club SaaS Platform - System Architecture

## Overview
A scalable, multi-tenant SaaS platform for customer loyalty management built with modern technologies.

## Architecture Principles
- **Modular Architecture**: Separated domains (auth, customers, purchases, loyalty, etc.)
- **Clean Architecture**: Dependency inversion, separation of concerns
- **SOLID Principles**: Single responsibility, open-closed, etc.
- **Multi-tenant Ready**: Designed for future multi-tenant expansion with tenant isolation

## Technology Stack

### Frontend
- React 18 with TypeScript
- Vite for build tooling
- TailwindCSS for styling
- Zustand for state management
- TanStack Query for server state
- React Hook Form + Zod for forms
- Recharts for analytics
- Responsive mobile-first design
- RTL support for Persian

### Backend
- Python 3.11+ with FastAPI
- SQLAlchemy ORM with PostgreSQL
- Redis for caching and sessions
- Celery for background tasks
- JWT for authentication
- Alembic for migrations

### Infrastructure
- Docker containerization
- Environment-based configuration
- Rate limiting and security
- Comprehensive logging and error handling

## System Architecture Diagram

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React SPA     │    │   FastAPI       │    │   PostgreSQL    │
│   (Admin +      │◄──►│   Backend       │◄──►│   Database      │
│    Customer)    │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │   Redis Cache   │
                    │   & Sessions    │
                    └─────────────────┘
                                 │
                    ┌─────────────────┐
                    │   Celery        │
                    │   Workers       │
                    └─────────────────┘
```

## Domain Modules

### 1. Authentication & Authorization
- JWT-based auth with refresh tokens
- Role-based access control (Super Admin, Business Owner, Staff)
- OTP for password reset and customer login
- Session management

### 2. Customer Management
- CRUD operations for customers
- Advanced search, filtering, pagination
- Customer profiles with analytics
- Customer types and tagging

### 3. Purchase Management
- Manual purchase registration
- Purchase analytics and reporting
- Integration with loyalty system

### 4. Loyalty Points Engine
- Dynamic rule-based point calculation
- Points ledger per customer
- Tier system (Bronze, Silver, Gold, Platinum)
- Point expiration and manual adjustments

### 5. Dashboard & Analytics
- Real-time KPIs and metrics
- Interactive charts and graphs
- Customer segmentation analytics

### 6. Notifications
- SMS integration abstraction layer
- Automated notifications for various events
- Configurable templates

## API Structure

```
/api/v1/
├── auth/
│   ├── login
│   ├── logout
│   ├── refresh
│   ├── forgot-password
│   └── reset-password
├── customers/
│   ├── GET /customers
│   ├── POST /customers
│   ├── GET /customers/{id}
│   ├── PUT /customers/{id}
│   └── DELETE /customers/{id}
├── purchases/
│   ├── GET /purchases
│   ├── POST /purchases
│   └── GET /purchases/{id}
├── loyalty/
│   ├── rules/
│   ├── points/
│   └── tiers/
├── dashboard/
│   ├── stats
│   ├── charts
│   └── reports
└── notifications/
    ├── templates
    └── send
```

## Database Schema Overview

### Core Tables
- users (system users)
- customers
- purchases
- loyalty_rules
- point_transactions
- customer_tiers
- notifications
- audit_logs

### Future Multi-tenant Extension
- Add tenant_id to all tables
- Row-level security policies
- Tenant-specific configurations

## Security Considerations
- Input validation with Pydantic
- SQL injection prevention with SQLAlchemy
- XSS protection in frontend
- CSRF protection
- Rate limiting
- Audit logging
- Data encryption for sensitive fields

## Scalability Features
- Database indexing on frequently queried fields
- Redis caching for performance
- Background job processing with Celery
- Horizontal scaling ready with Docker

## Deployment Strategy
- Docker Compose for development
- Kubernetes ready for production
- Environment-specific configurations
- CI/CD pipeline integration</content>
<parameter name="filePath">docs/architecture.md