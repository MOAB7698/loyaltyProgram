# API Structure

## Base URL
`/api/v1/`

## Authentication Endpoints
- `POST /auth/login` - User login
- `POST /auth/logout` - User logout
- `POST /auth/refresh` - Refresh token
- `POST /auth/forgot-password` - Forgot password
- `POST /auth/reset-password` - Reset password

## Customer Endpoints
- `GET /customers` - List customers with search, filter, pagination
- `POST /customers` - Create customer
- `GET /customers/{id}` - Get customer details
- `PUT /customers/{id}` - Update customer
- `DELETE /customers/{id}` - Delete customer
- `GET /customers/{id}/purchases` - Customer purchase history
- `GET /customers/{id}/points` - Customer points ledger

## Purchase Endpoints
- `GET /purchases` - List purchases
- `POST /purchases` - Register purchase
- `GET /purchases/{id}` - Get purchase details

## Loyalty Endpoints
- `GET /loyalty/rules` - List loyalty rules
- `POST /loyalty/rules` - Create rule
- `PUT /loyalty/rules/{id}` - Update rule
- `DELETE /loyalty/rules/{id}` - Delete rule
- `GET /loyalty/tiers` - List tiers
- `POST /loyalty/tiers` - Create tier

## Dashboard Endpoints
- `GET /dashboard/stats` - Dashboard statistics
- `GET /dashboard/charts` - Chart data
- `GET /dashboard/top-customers` - Top customers
- `GET /dashboard/revenue-trends` - Revenue trends

## Notification Endpoints
- `GET /notifications` - List notifications
- `POST /notifications/send` - Send notification
- `GET /notifications/templates` - List templates

## Response Format
All responses follow this structure:

```json
{
  "success": true,
  "data": { ... },
  "message": "Optional message",
  "pagination": { ... } // for list endpoints
}
```

Error responses:
```json
{
  "success": false,
  "error": "Error message",
  "details": { ... }
}
```

## Authentication
All protected endpoints require `Authorization: Bearer <token>` header.

## Rate Limiting
- 100 requests per minute for authenticated users
- 10 requests per minute for unauthenticated

## Versioning
API version is included in the URL path (`/api/v1/`).