from fastapi import APIRouter, HTTPException, status
from app.models import LoginRequest, AuthResponse
from app.config import settings
from app.auth import create_access_token, create_refresh_token
from app.utils import ResponseUtils, logger


router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login", response_model=dict)
async def login(request: LoginRequest):
    """
    Login with email and password
    """
    try:
        # Check if credentials match hardcoded admin
        if request.email != settings.ADMIN_EMAIL or request.password != settings.ADMIN_PASSWORD:
            logger.warn("Login attempt with invalid credentials", email=request.email)
            return ResponseUtils.error("Invalid email or password", 401)
        
        # Generate JWT tokens
        payload = {
            "id": "1",
            "email": settings.ADMIN_EMAIL,
            "role": "admin"
        }
        
        token = create_access_token(payload)
        refresh_token = create_refresh_token(payload)
        
        login_data = {
            "token": token,
            "refreshToken": refresh_token,
            "user": {
                "id": "1",
                "email": settings.ADMIN_EMAIL,
                "role": "admin"
            },
            "expiresIn": "7d"  # Changed from seconds to string format
        }
        
        logger.info("Login successful", email=settings.ADMIN_EMAIL)
        return ResponseUtils.success("Login successful", login_data)
        
    except Exception as e:
        logger.error("Login error", error=str(e))
        return ResponseUtils.error("Internal server error", 500)
