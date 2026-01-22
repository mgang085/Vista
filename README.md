# Aruba Central Portal

A comprehensive Docker-based application for managing HPE Greenlake Platform and Aruba Central deployments. This application provides MSP and customer workspace management, device inventory tracking, firmware compliance monitoring, and conference network deployment tools.

## Features

### Core Functionality
- **Multi-tenant Management**: Manage multiple customer workspaces and MSP environments
- **Device Inventory**: Track all network devices including switches, APs, gateways, and controllers
- **Real-time Monitoring**: Monitor device health, performance metrics, and client connections
- **Firmware Compliance**: Track and manage firmware versions across your infrastructure
- **Conference Tool**: Schedule and deploy temporary SSIDs for events and conferences

### Security & Access Control
- **RBAC (Role-Based Access Control)**: Fine-grained permissions and site-based access control
- **Multiple Authentication Methods**:
  - Local user database with bcrypt password hashing
  - SAML 2.0 integration (configurable)
  - TACACS+ support (configurable)
- **Default admin user** for initial setup

### User Interface
- **Responsive Web GUI**: Modern Material-UI based interface
- **Multiple Themes**: Light, Dark, High Contrast, and Colorblind modes
- **Custom Branding**: Upload organization logos
- **Comprehensive Dashboard**: Aggregate data from all customer sites

### Key Pages

1. **Main Dashboard**
   - Total device count and breakdown by type
   - Health status overview
   - Site statistics
   - Troubleshooting suggestions

2. **User & Application Visibility**
   - Top applications by usage
   - Client experience scoring
   - Device type breakdown
   - Token expiration monitoring

3. **Firmware Compliance**
   - Version comparison and compliance tracking
   - Categorized by device type (switches, APs, gateways)
   - Automatic firmware version retrieval
   - Compliance reporting

4. **Reports**
   - Generate reports from current data
   - Schedule automated reports
   - Email delivery options
   - Export as CSV or PDF

5. **Settings**
   - Theme customization
   - User profile management
   - Photo upload
   - Logo customization
   - API token management

6. **Operational Insights**
   - Change tracking and audit logs
   - API health monitoring
   - License/subscription compliance
   - Automated remediation suggestions

7. **Conference Tool**
   - Schedule SSID deployments
   - Automatic removal after events
   - AP group targeting

## Technology Stack

### Backend
- **FastAPI**: Modern Python web framework with async support
- **PostgreSQL**: Relational database for data persistence
- **Redis**: Caching and session management
- **SQLAlchemy**: Async ORM for database operations
- **Celery**: Background task processing

### Frontend
- **React 18**: Modern UI framework
- **TypeScript**: Type-safe JavaScript
- **Material-UI (MUI)**: Comprehensive component library
- **React Router**: Client-side routing
- **Axios**: HTTP client for API communication
- **Chart.js & Recharts**: Data visualization

### Infrastructure
- **Docker**: Containerization
- **Docker Compose**: Multi-container orchestration
- **Nginx**: Reverse proxy and static file serving

## Prerequisites

- Docker Engine 20.10+
- Docker Compose 2.0+
- Aruba Central API credentials
- HPE Greenlake API credentials (optional)

## Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Vista
```

### 2. Configure Environment Variables

Create a `.env` file in the `backend` directory:

```bash
cp backend/.env.example backend/.env
```

Edit `backend/.env` and configure:

```env
# Required: Aruba Central API credentials
ARUBA_CLIENT_ID=your_client_id
ARUBA_CLIENT_SECRET=your_client_secret
ARUBA_CUSTOMER_ID=your_customer_id

# Optional: HPE Greenlake credentials
HPE_CLIENT_ID=your_hpe_client_id
HPE_CLIENT_SECRET=your_hpe_client_secret

# Security
SECRET_KEY=generate_a_secure_random_key_here

# Optional: SAML 2.0
SAML_ENABLED=False
SAML_METADATA_URL=
SAML_ENTITY_ID=
SAML_ACS_URL=

# Optional: TACACS+
TACACS_ENABLED=False
TACACS_HOST=
TACACS_SECRET=
```

### 3. Start the Application

```bash
docker-compose up -d
```

This will start:
- PostgreSQL database (port 5432)
- Redis cache (port 6379)
- Backend API (port 8000)
- Frontend UI (port 3000)
- Nginx reverse proxy (port 80)

### 4. Access the Application

Open your browser and navigate to:
- **Application**: http://localhost
- **API Documentation**: http://localhost/api/docs
- **API Redoc**: http://localhost/api/redoc

### 5. Initial Setup

#### Create Default Admin User

```bash
docker-compose exec backend python -c "
from app.core.database import AsyncSessionLocal
from app.models.user import User
from app.core.security import get_password_hash
import asyncio

async def create_admin():
    async with AsyncSessionLocal() as db:
        admin = User(
            username='admin',
            email='admin@example.com',
            hashed_password=get_password_hash('admin123'),
            is_superuser=True,
            is_active=True,
            auth_method='local'
        )
        db.add(admin)
        await db.commit()
        print('Admin user created: username=admin, password=admin123')

asyncio.run(create_admin())
"
```

**Important**: Change the default admin password immediately after first login!

## API Integration

### Aruba Central API

The application uses the Aruba Central API to:
- Retrieve device inventory
- Monitor device health and performance
- Manage configurations
- Track firmware versions
- Monitor client connections
- Manage WLANs/SSIDs
- Access audit logs

API Documentation: https://developer.arubanetworks.com/central/docs/central-about

### Getting API Credentials

1. Log in to Aruba Central
2. Navigate to Account Home → API Gateway
3. Create a new API application
4. Note your Client ID and Client Secret
5. Configure in `.env` file

## Architecture

```
┌─────────────────┐
│   Nginx (80)    │  ← Entry point
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
┌───▼───┐ ┌──▼──────┐
│Frontend│ │ Backend │
│ (3000) │ │ (8000)  │
└────────┘ └───┬─────┘
              │
         ┌────┴────┐
         │         │
    ┌────▼───┐ ┌──▼────┐
    │PostgreSQL│ │ Redis │
    │  (5432)  │ │(6379) │
    └──────────┘ └───────┘
```

## Development

### Running in Development Mode

The Docker Compose setup is configured for development with:
- Hot reload for both frontend and backend
- Volume mounting for live code updates
- Debug mode enabled

### Backend Development

```bash
# Access backend container
docker-compose exec backend bash

# Run migrations
alembic upgrade head

# Create new migration
alembic revision --autogenerate -m "Description"

# Run tests
pytest
```

### Frontend Development

```bash
# Access frontend container
docker-compose exec frontend sh

# Install new package
npm install package-name

# Build for production
npm run build
```

## Database Migrations

```bash
# Create a new migration
docker-compose exec backend alembic revision --autogenerate -m "Add new table"

# Apply migrations
docker-compose exec backend alembic upgrade head

# Rollback migration
docker-compose exec backend alembic downgrade -1
```

## API Endpoints

### Authentication
- `POST /api/v1/auth/login` - Login with username/password
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/refresh` - Refresh access token

### Devices
- `GET /api/v1/devices/` - List all devices
- `GET /api/v1/devices/{serial}` - Get device details
- `GET /api/v1/devices/inventory/all` - Get complete inventory

### Dashboard
- `GET /api/v1/dashboard/summary` - Get dashboard summary
- `GET /api/v1/dashboard/devices/health` - Get device health
- `GET /api/v1/dashboard/troubleshooting/suggestions` - Get troubleshooting tips

### Firmware
- `GET /api/v1/firmware/compliance` - Get compliance report
- `GET /api/v1/firmware/rules` - List compliance rules
- `POST /api/v1/firmware/rules` - Create compliance rule

### Reports
- `GET /api/v1/reports/` - List reports
- `POST /api/v1/reports/` - Create report
- `GET /api/v1/reports/schedules` - List scheduled reports
- `POST /api/v1/reports/schedules` - Schedule report

### Conference Tool
- `GET /api/v1/conference/schedules` - List schedules
- `POST /api/v1/conference/schedules` - Create schedule
- `DELETE /api/v1/conference/schedules/{id}` - Delete schedule

### Settings
- `GET /api/v1/settings/theme` - Get theme settings
- `PUT /api/v1/settings/theme` - Update theme
- `POST /api/v1/settings/upload-photo` - Upload user photo
- `POST /api/v1/settings/upload-logo` - Upload org logo

## Troubleshooting

### Container won't start

```bash
# Check logs
docker-compose logs backend
docker-compose logs frontend

# Rebuild containers
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Database connection errors

```bash
# Ensure database is healthy
docker-compose ps

# Reset database
docker-compose down -v
docker-compose up -d
```

### API authentication errors

1. Verify Aruba Central credentials in `.env`
2. Check token expiration in Operational Insights page
3. Manually refresh tokens if needed

## Security Considerations

1. **Change default credentials** immediately after deployment
2. **Use strong SECRET_KEY** in production
3. **Enable HTTPS** with proper SSL certificates
4. **Configure CORS** appropriately for your domain
5. **Regularly update** dependencies and base images
6. **Backup database** regularly
7. **Monitor API tokens** for expiration
8. **Review audit logs** periodically

## Production Deployment

For production deployment:

1. **Use production-grade secrets**
2. **Enable HTTPS** (configure Nginx with SSL)
3. **Set DEBUG=False** in backend
4. **Use managed database** service
5. **Configure backup** strategy
6. **Set up monitoring** and alerting
7. **Use environment-specific** configuration
8. **Implement rate limiting**
9. **Configure log aggregation**

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

[Specify your license here]

## Support

For issues and questions:
- GitHub Issues: [Repository Issues URL]
- Documentation: [Documentation URL]
- Aruba Central API Docs: https://developer.arubanetworks.com/central/docs/central-about

## Acknowledgments

- Aruba Networks for the Central API
- HPE for Greenlake Platform
- FastAPI, React, and all open-source contributors
