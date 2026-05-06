# EVE License Server - Backend Infrastructure

Production-grade license management, payment processing, and monitoring system for DriveOptimizer.

## Quick Start

### Development Environment

```bash
# Clone repository
git clone <repo>
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env with your Stripe keys and configuration

# Initialize database
python -c "from src.database import init_db; init_db()"

# Run server
python -m flask --app src.api.app run
```

Visit `http://localhost:5000/health` to verify.

### Docker Setup (Recommended)

```bash
# Build and run full stack
docker-compose up -d

# Check logs
docker-compose logs -f api

# Stop everything
docker-compose down
```

Services available:
- API: `http://localhost:5000`
- PostgreSQL: `localhost:5432`
- Redis: `localhost:6379`
- Nginx: `http://localhost`

## Architecture

```
Clients (Windows/Mac)
    │
    ├─ HTTPS
    │
Nginx Load Balancer
    │
    ├─ API Instance 1
    ├─ API Instance 2
    └─ API Instance 3
    │
Database (PostgreSQL)
    │
    ├─ Primary
    ├─ Read Replica 1
    └─ Read Replica 2
    │
Cache (Redis)
    │
    └─ Sessions & Rate Limits
```

## API Endpoints

### License Management

**Generate License**
```
POST /api/licenses/generate
Content-Type: application/json

{
  "user_id": "user-123",
  "user_email": "user@example.com",
  "tier": "pro"  // free, pro, enterprise
}

Response: 201
{
  "success": true,
  "license_id": "lic-abc123",
  "license_key": "XXXX-XXXX-XXXX-XXXX",
  "tier": "pro",
  "expires_at": "2027-05-05T00:00:00Z"
}
```

**Validate License**
```
POST /api/licenses/validate
Content-Type: application/json

{
  "license_key": "XXXX-XXXX-XXXX-XXXX"
}

Response: 200
{
  "valid": true,
  "reason": "License is valid",
  "license": {
    "tier": "pro",
    "status": "active",
    "expires_at": "2027-05-05T00:00:00Z"
  }
}
```

**Activate License**
```
POST /api/licenses/activate
Content-Type: application/json

{
  "license_key": "XXXX-XXXX-XXXX-XXXX",
  "machine_id": "device-uuid"  // optional
}

Response: 200
{
  "success": true,
  "message": "License activated successfully",
  "license": {
    "id": "lic-abc123",
    "tier": "pro",
    "status": "active",
    "offline_valid_until": "2026-06-05T00:00:00Z"
  }
}
```

**Get License Status**
```
GET /api/licenses/status/{license_key}

Response: 200
{
  "found": true,
  "license_id": "lic-abc123",
  "user_email": "user@example.com",
  "tier": "pro",
  "status": "active",
  "activated": true,
  "is_expired": false,
  "expires_at": "2027-05-05T00:00:00Z",
  "activation_count": 1,
  "validation_count": 42
}
```

### Payment Processing

**Create Payment Intent**
```
POST /api/payments/intent
Content-Type: application/json

{
  "user_id": "user-123",
  "user_email": "user@example.com",
  "tier": "pro",
  "state": "CA"  // optional, for tax calculation
}

Response: 201
{
  "success": true,
  "intent_id": "pi_1234567890",
  "client_secret": "pi_xxx_secret_xxx",
  "amount": 4999,           // cents
  "tax_amount": 362,        // cents
  "total": 5361             // cents
}
```

**Webhook Handler**
```
POST /api/payments/webhook
Content-Type: application/json
Stripe-Signature: t=...,v1=...

{
  "type": "payment_intent.succeeded",
  "data": {
    "object": {
      "id": "pi_1234567890"
    }
  }
}

Response: 200
{
  "success": true,
  "message": "Payment processed successfully",
  "license_key": "XXXX-XXXX-XXXX-XXXX"
}
```

### Monitoring

**System Health**
```
GET /api/monitoring/health

Response: 200
{
  "status": "green",
  "active_licenses": 8432,
  "expired_licenses": 12,
  "recent_activations_1h": 23
}
```

**Dashboard Metrics**
```
GET /api/monitoring/metrics

Response: 200
{
  "system_health": {...},
  "licenses": {...},
  "payments": {...},
  "users": {...},
  "errors": {...},
  "api_performance": {...}
}
```

**Capacity Check**
```
GET /api/monitoring/capacity

Response: 200
{
  "utilization_percent": 84.32,
  "baseline_capacity": 10000,
  "active_users": 8432,
  "headroom_percent": 15.68,
  "warnings": ["License server CPU >80%"],
  "critical": true
}
```

## Configuration

### Environment Variables

```bash
# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/eve_licenses

# Stripe
STRIPE_PUBLIC_KEY=pk_test_...
STRIPE_SECRET_KEY=sk_test_...
STRIPE_WEBHOOK_SECRET=whsec_test_...

# Server
PORT=5000
DEBUG=False
ENVIRONMENT=production

# Security
SECRET_KEY=your-secret-key
API_KEY=your-api-key
```

### Settings

Edit `config/settings.py` for:
- License tier pricing and validity
- Tax rates by state
- Rate limits
- Capacity thresholds
- Monitoring intervals

## Database

### Schema

```
users
  - id (UUID, PK)
  - email (unique, indexed)
  - password_hash
  - created_at, updated_at
  - last_login, is_active

licenses
  - id (UUID, PK)
  - license_key (unique, indexed)
  - user_id, user_email
  - tier, status
  - expires_at, activated_at
  - offline_valid_until
  - activation_count, validation_count

payments
  - id (UUID, PK)
  - stripe_payment_id (unique)
  - user_id, user_email, license_id
  - amount, currency, status
  - tax_amount, tax_jurisdiction

crash_reports
  - id, license_id, user_id
  - error_type, error_message, stack_trace
  - system info (memory, disk, cpu)
  - created_at, processed

system_diagnostics
  - id, license_id, user_id
  - drive/memory/cpu info
  - optimization_runs, space_freed
  - user_consented (GDPR)

audit_logs
  - id, action, resource_type, resource_id
  - user_id, ip_address, status
  - details, created_at
```

## Deployment

### Production (Linux/AWS)

```bash
# Install dependencies
sudo apt-get install python3.11 python3-pip postgresql redis-server nginx

# Clone repo
git clone <repo>
cd backend

# Setup Python environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Configure environment
nano .env  # Set production values

# Initialize database
python -c "from src.database import init_db; init_db()"

# Run with Gunicorn
gunicorn --workers 8 --bind 0.0.0.0:5000 \
  --access-logfile /var/log/eve/access.log \
  --error-logfile /var/log/eve/error.log \
  src.api.app:app

# Setup systemd service (optional)
# Copy eve-license-server.service to /etc/systemd/system/
systemctl enable eve-license-server
systemctl start eve-license-server
```

### Docker

```bash
# Build image
docker build -t eve-license-server .

# Run container
docker run -p 5000:5000 \
  -e DATABASE_URL=postgresql://... \
  -e STRIPE_SECRET_KEY=sk_live_... \
  eve-license-server

# Or use docker-compose
docker-compose -f docker-compose.yml up -d
```

## Testing

```bash
# Run tests
pytest tests/

# With coverage
pytest --cov=src tests/

# Run specific test
pytest tests/test_license_service.py -v
```

## Monitoring

### Metrics Dashboard

Access `http://localhost:5000/api/monitoring/metrics` for real-time metrics.

### Alert Thresholds

- CPU utilization >80%
- Database connections >90%
- Payment failure rate >5%
- API response time >500ms
- Crash reports >10/hour
- License validation failures >1%

## Security

- All endpoints require HTTPS (TLS 1.2+)
- Rate limiting: 10 validates/hour per IP
- Webhook signature verification (Stripe)
- Password hashing (bcrypt)
- SQL injection protection (SQLAlchemy ORM)
- CSRF protection (Flask)
- CORS configured
- Audit logging enabled

## Support

### Common Issues

**Cannot connect to database?**
- Verify DATABASE_URL in .env
- Check PostgreSQL is running
- Verify credentials

**Stripe webhook not firing?**
- Verify STRIPE_WEBHOOK_SECRET
- Check webhook URL is publicly accessible
- Review Stripe dashboard logs

**Database performance slow?**
- Check indexes: `ANALYZE;`
- Monitor query plans: `EXPLAIN ANALYZE ...`
- Consider read replicas

### Logs

```bash
# Check application logs
docker-compose logs -f api

# PostgreSQL logs
docker-compose logs -f postgres

# Nginx logs
docker-compose logs -f nginx
```

## Development

### Project Structure

```
backend/
├── src/
│   ├── api/
│   │   └── app.py           # Flask application
│   ├── database/
│   │   ├── __init__.py      # DB initialization
│   │   └── models.py        # SQLAlchemy models
│   ├── license/
│   │   └── service.py       # License service
│   ├── payment/
│   │   └── stripe_service.py # Stripe integration
│   └── monitoring/
│       └── metrics.py       # Metrics collection
├── config/
│   └── settings.py          # Configuration
├── tests/
│   └── (test files)
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

### Adding Features

1. Add database model to `models.py`
2. Create service logic in appropriate module
3. Add Flask route to `app.py`
4. Write tests
5. Update this README

## License

Copyright (c) 2026 EVE Project. All rights reserved.

## Contributing

See CONTRIBUTING.md for guidelines.
