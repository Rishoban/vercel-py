from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # Server Configuration
    PORT: int = 8000
    HOST: str = "0.0.0.0"
    ENVIRONMENT: str = "development"
    
    # JWT Configuration
    JWT_SECRET: str = "fallback-secret-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRES_IN: int = 604800  # 7 days in seconds
    JWT_REFRESH_SECRET: str = "fallback-refresh-secret"
    JWT_REFRESH_EXPIRES_IN: int = 2592000  # 30 days in seconds
    
    # Admin Credentials
    ADMIN_EMAIL: str = "admin@gmail.com"
    ADMIN_PASSWORD: str = "123456"
    
    # Hostaway API
    HOSTAWAY_CLIENT_ID: str = "61148"
    HOSTAWAY_CLIENT_SECRET: str = "f94377ebbbb479490bb3ec364649168dc443dda2e4830facaf5de2e74ccc9152"
    HOSTAWAY_AUTH_URL: str = "https://api.hostaway.com/v1/accessTokens"
    HOSTAWAY_REVIEWS_URL: str = "https://api.hostaway.com/v1/reviews"
    
    # API Configuration
    API_VERSION: str = "1.0.0"
    API_PREFIX: str = "/api/v1"
    
    # Logging
    LOG_LEVEL: str = "info"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
