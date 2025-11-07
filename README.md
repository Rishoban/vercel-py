# Flux-Py - FastAPI Backend

A production-ready FastAPI implementation mirroring the flex-backend Node.js API functionalities.

## Features

- **Authentication & Authorization**: JWT-based authentication with access and refresh tokens
- **Review Management**: Complete CRUD operations for reviews with pagination and filtering
- **Dashboard Statistics**: Real-time analytics and metrics
- **Form Dropdowns**: Dynamic dropdown data for channels, properties, and statuses
- **Health Checks**: Comprehensive health monitoring endpoints
- **Background Sync**: Automatic review synchronization with Hostaway API
- **No CORS**: All endpoints are configured without CORS middleware

## Project Structure

```
Flux-Py/
├── app/
│   ├── routes/
│   │   ├── auth_routes.py        # Authentication endpoints
│   │   ├── review_routes.py      # Review management endpoints
│   │   ├── dashboard_routes.py   # Dashboard and form data endpoints
│   │   └── health_routes.py      # Health check endpoints
│   ├── services/
│   │   └── review_service.py     # Review sync service
│   ├── auth.py                   # JWT authentication utilities
│   ├── config.py                 # Application configuration
│   ├── models.py                 # Pydantic models
│   └── utils.py                  # Utility functions and logging
├── main.py                       # Application entry point
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment variables example
└── README.md                     # This file
```

## Installation

1. **Clone the repository** (if applicable)

2. **Create a virtual environment**:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   ```powershell
   cp .env.example .env
   ```
   Edit `.env` file with your configuration.

## Running the Application

### Development Mode
```powershell
python main.py
```

### Production Mode with Uvicorn
```powershell
uvicorn main:app --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

## API Documentation

Once the server is running, access the interactive API documentation:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Authentication
- `POST /api/v1/auth/login` - Login with email and password

### Reviews
- `GET /api/v1/reviews` - Get all reviews (paginated)
- `GET /api/v1/reviews/stats` - Get review statistics
- `GET /api/v1/reviews/{id}` - Get specific review
- `POST /api/v1/reviews/sync` - Manually trigger review sync
- `PATCH /api/v1/reviews/{id}/approve` - Approve a review
- `PATCH /api/v1/reviews/{id}/publish` - Publish a review
- `PATCH /api/v1/reviews/{id}/reject` - Reject a review

### Dashboard & Form Data
- `GET /api/v1/dashboard/stats` - Get dashboard statistics
- `GET /api/v1/form/dropdowns` - Get form dropdown data
- `GET /api/v1/channels` - Get channels list
- `GET /api/v1/properties` - Get properties list
- `GET /api/v1/hello` - Hello message endpoint
- `GET /api/v1/status` - API status

### Health Checks
- `GET /health` - Health check
- `GET /health/ready` - Readiness check
- `GET /health/live` - Liveness check

## Authentication

All endpoints except `/auth/login` and `/health/*` require authentication using JWT Bearer tokens.

### Login Example:
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@gmail.com", "password": "123456"}'
```

### Authenticated Request Example:
```bash
curl -X GET "http://localhost:8000/api/v1/reviews" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `PORT` | Server port | `8000` |
| `HOST` | Server host | `0.0.0.0` |
| `ENVIRONMENT` | Environment (development/production) | `development` |
| `JWT_SECRET` | JWT signing secret | Required |
| `JWT_REFRESH_SECRET` | JWT refresh token secret | Required |
| `ADMIN_EMAIL` | Admin email | `admin@gmail.com` |
| `ADMIN_PASSWORD` | Admin password | `123456` |
| `HOSTAWAY_CLIENT_ID` | Hostaway API client ID | Required |
| `HOSTAWAY_CLIENT_SECRET` | Hostaway API client secret | Required |

## Features Comparison with flex-backend

✅ **Implemented Features:**
- Complete authentication system with JWT
- All review management endpoints
- Dashboard statistics
- Form dropdown data (statuses, channels, properties)
- Health check endpoints
- Background review sync service
- Pagination and filtering
- Request validation
- Structured logging
- Error handling

## Development

### Code Style
The project follows Python best practices with:
- Type hints
- Pydantic models for validation
- Async/await for I/O operations
- Structured logging

### Testing
```powershell
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest
```

## License

This project mirrors the functionality of flex-backend.

## Notes

- **No CORS**: This implementation does not include CORS middleware as requested
- **Mock Data**: Includes mock review data for testing
- **Background Sync**: Automatically syncs with Hostaway API every 4 hours
- **JWT Tokens**: Access tokens expire in 7 days, refresh tokens in 30 days
