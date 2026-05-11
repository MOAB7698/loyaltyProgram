# Database Schema - Customer Loyalty Club

## Overview
PostgreSQL database with normalized schema supporting customer loyalty operations.

## Core Tables

### users
System users for authentication and authorization.
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    role VARCHAR(50) NOT NULL CHECK (role IN ('super_admin', 'business_owner', 'staff')),
    is_active BOOLEAN DEFAULT TRUE,
    last_login TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### customers
Customer information and profiles.
```sql
CREATE TABLE customers (
    id SERIAL PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    mobile VARCHAR(20) UNIQUE NOT NULL,
    customer_type_id INTEGER REFERENCES customer_types(id),
    birth_date DATE,
    gender VARCHAR(10) CHECK (gender IN ('male', 'female', 'other')),
    city VARCHAR(100),
    tags TEXT[], -- Array of tags
    description TEXT,
    total_spending DECIMAL(12,2) DEFAULT 0,
    purchase_count INTEGER DEFAULT 0,
    loyalty_points INTEGER DEFAULT 0,
    current_tier_id INTEGER REFERENCES customer_tiers(id),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    deleted_at TIMESTAMP -- Soft delete
);
```

### customer_types
Predefined and custom customer types.
```sql
CREATE TABLE customer_types (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    is_custom BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);
```

### purchases
Purchase transactions.
```sql
CREATE TABLE purchases (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    amount DECIMAL(12,2) NOT NULL,
    purchase_date TIMESTAMP NOT NULL,
    description TEXT,
    invoice_number VARCHAR(100),
    staff_name VARCHAR(100),
    branch VARCHAR(100),
    created_at TIMESTAMP DEFAULT NOW()
);
```

### loyalty_rules
Dynamic loyalty point rules.
```sql
CREATE TABLE loyalty_rules (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    rule_type VARCHAR(50) NOT NULL, -- 'per_amount', 'fixed', 'event', 'manual', 'count_based', 'vip_multiplier'
    config JSONB NOT NULL, -- Rule configuration
    priority INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    expiration_date TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### point_transactions
Point transaction ledger.
```sql
CREATE TABLE point_transactions (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    points INTEGER NOT NULL,
    transaction_type VARCHAR(20) NOT NULL CHECK (transaction_type IN ('earned', 'used', 'expired', 'manual')),
    rule_id INTEGER REFERENCES loyalty_rules(id),
    purchase_id INTEGER REFERENCES purchases(id),
    description TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);
```

### customer_tiers
Loyalty tiers.
```sql
CREATE TABLE customer_tiers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    min_spending DECIMAL(12,2),
    min_purchases INTEGER,
    points_required INTEGER,
    multiplier DECIMAL(3,2) DEFAULT 1.0,
    benefits TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);
```

### customer_tier_assignments
Customer tier assignments history.
```sql
CREATE TABLE customer_tier_assignments (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    tier_id INTEGER NOT NULL REFERENCES customer_tiers(id),
    assigned_at TIMESTAMP DEFAULT NOW()
);
```

### notifications
Notification records.
```sql
CREATE TABLE notifications (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id) ON DELETE CASCADE,
    notification_type VARCHAR(50) NOT NULL, -- 'welcome', 'birthday', 'points_earned', 'promotion', 'thank_you'
    message TEXT NOT NULL,
    sent_at TIMESTAMP,
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'sent', 'failed')),
    provider VARCHAR(50), -- SMS provider used
    created_at TIMESTAMP DEFAULT NOW()
);
```

### audit_logs
Audit trail for changes.
```sql
CREATE TABLE audit_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    action VARCHAR(50) NOT NULL, -- 'create', 'update', 'delete'
    table_name VARCHAR(100) NOT NULL,
    record_id INTEGER NOT NULL,
    old_values JSONB,
    new_values JSONB,
    ip_address VARCHAR(45),
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);
```

## Indexes
```sql
-- Performance indexes
CREATE INDEX idx_customers_mobile ON customers(mobile);
CREATE INDEX idx_customers_type ON customers(customer_type_id);
CREATE INDEX idx_purchases_customer_date ON purchases(customer_id, purchase_date);
CREATE INDEX idx_point_transactions_customer ON point_transactions(customer_id);
CREATE INDEX idx_notifications_customer_status ON notifications(customer_id, status);
CREATE INDEX idx_audit_logs_table_record ON audit_logs(table_name, record_id);
CREATE INDEX idx_customers_deleted ON customers(deleted_at) WHERE deleted_at IS NULL;
```

## ERD Diagram (Text Representation)

```
┌─────────────┐     ┌─────────────┐
│   users     │     │  customers  │
│             │     │             │
│ id          │     │ id          │
│ email       │     │ first_name  │
│ password    │     │ last_name   │
│ role        │     │ mobile      │
│             │     │ type_id     │
└─────────────┘     └─────────────┘
        │                   │
        │                   │
        ▼                   ▼
┌─────────────┐     ┌─────────────┐
│ audit_logs  │     │ purchases   │
│             │◄────┤             │
│ user_id     │     │ customer_id │
│ action      │     │ amount      │
│ table_name  │     │ date        │
│ record_id   │     │ description │
│ changes     │     │             │
└─────────────┘     └─────────────┘
                        │
                        ▼
                ┌─────────────┐
                │point_trans  │
                │             │
                │ customer_id │
                │ points      │
                │ type        │
                │ rule_id     │
                │ purchase_id │
                └─────────────┘
                        │
                        ▼
                ┌─────────────┐
                │loyalty_rules│
                │             │
                │ name        │
                │ type        │
                │ config      │
                │ priority    │
                │ active      │
                └─────────────┘
```

## Multi-tenant Extension (Future)
For multi-tenant support, add `tenant_id` to all tables and create tenant table:

```sql
ALTER TABLE users ADD COLUMN tenant_id INTEGER REFERENCES tenants(id);
-- Repeat for all tables
```

## Seed Data
Insert initial data for customer types, tiers, and basic rules.</content>
<parameter name="filePath">docs/database_schema.md