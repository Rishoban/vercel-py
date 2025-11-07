from fastapi import APIRouter
from app.utils import ResponseUtils
from app.config import settings
import psutil
import time


router = APIRouter(prefix="/health", tags=["Health"])

start_time = time.time()


@router.get("", response_model=dict)
async def health_check():
    """Health check endpoint"""
    try:
        uptime = time.time() - start_time
        memory_info = psutil.Process().memory_info()
        
        health = {
            "status": "OK",
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime()),
            "uptime": uptime,
            "environment": settings.ENVIRONMENT,
            "version": settings.API_VERSION,
            "services": {
                "memory": {
                    "used": round(memory_info.rss / 1024 / 1024, 2),
                    "total": round(psutil.virtual_memory().total / 1024 / 1024, 2)
                }
            }
        }
        
        return ResponseUtils.success("Service is healthy", health)
        
    except Exception as e:
        return ResponseUtils.error("Health check failed", 503)


@router.get("/ready", response_model=dict)
async def readiness_check():
    """Readiness check endpoint"""
    try:
        return ResponseUtils.success("Service is ready")
    except Exception as e:
        return ResponseUtils.error("Readiness check failed", 503)


@router.get("/live", response_model=dict)
async def liveness_check():
    """Liveness check endpoint"""
    return ResponseUtils.success("Service is alive")
