# Quick Start Guide - Flux-Py

## Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

## Installation & Setup

### 1. Navigate to the project directory
```powershell
cd r:\Projects\Flux-Py
```

### 2. Quick Start (Automated)
Simply run the start script:
```powershell
.\start.ps1
```

This will:
- Create a virtual environment if needed
- Install all dependencies
- Copy .env.example to .env if needed
- Start the FastAPI server

### 3. Manual Setup (Alternative)

#### Create virtual environment
```powershell
python -m venv venv
```

#### Activate virtual environment
```powershell
.\venv\Scripts\Activate.ps1
```

#### Install dependencies
```powershell
pip install -r requirements.txt
```

#### Set up environment variables
```powershell
Copy-Item .env.example .env
```

#### Run the application
```powershell
python main.py
```

## Access the API

Once running, access:
- **API Base**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

## Testing the API

### 1. Login
```powershell
$response = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/auth/login" `
    -Method POST `
    -ContentType "application/json" `
    -Body '{"email":"admin@gmail.com","password":"123456"}'

$token = $response.data.token
Write-Host "Token: $token"
```

### 2. Get Reviews (Authenticated)
```powershell
$headers = @{
    "Authorization" = "Bearer $token"
}

Invoke-RestMethod -Uri "http://localhost:8000/api/v1/reviews?page=1&limit=10" `
    -Method GET `
    -Headers $headers
```

### 3. Get Dashboard Stats
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/dashboard/stats" `
    -Method GET `
    -Headers $headers
```

### 4. Health Check (No Auth Required)
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/health" -Method GET
```

## Common Commands

### Stop the server
Press `Ctrl+C` in the terminal

### Deactivate virtual environment
```powershell
deactivate
```

### Update dependencies
```powershell
pip install -r requirements.txt --upgrade
```

### View logs
Logs are printed to console in real-time

## Default Credentials

- **Email**: admin@gmail.com
- **Password**: 123456

## Port Configuration

Default port is 8000. To change:
1. Edit `.env` file
2. Change `PORT=8000` to your desired port
3. Restart the server

## Troubleshooting

### Port already in use
```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill the process (replace PID with actual process ID)
taskkill /PID <PID> /F
```

### Virtual environment activation issues
```powershell
# Allow script execution
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Module not found errors
```powershell
# Ensure virtual environment is activated
.\venv\Scripts\Activate.ps1

# Reinstall dependencies
pip install -r requirements.txt
```

## Development Mode

The application runs in development mode by default with:
- Auto-reload on code changes
- Detailed error messages
- Console logging

## Next Steps

1. ✅ Server is running
2. 📖 Check API documentation at http://localhost:8000/docs
3. 🔑 Login to get authentication token
4. 🚀 Start making API requests
5. 📊 View dashboard statistics
6. 📝 Manage reviews

## API Endpoints Summary

- **Auth**: `/api/v1/auth/login`
- **Reviews**: `/api/v1/reviews`, `/api/v1/reviews/{id}`, etc.
- **Dashboard**: `/api/v1/dashboard/stats`
- **Form Data**: `/api/v1/form/dropdowns`, `/api/v1/channels`, `/api/v1/properties`
- **Health**: `/health`, `/health/ready`, `/health/live`

For complete API documentation, visit http://localhost:8000/docs
