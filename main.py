from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.config import settings
from app.routes import auth_routes, review_routes, dashboard_routes, health_routes
from app.services.review_service import review_service
from app.utils import logger, ResponseUtils


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("Starting Flux-Py API", version=settings.API_VERSION, environment=settings.ENVIRONMENT)
    
    # Start background review sync
    await review_service.start_background_sync()
    logger.info("Background services started")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Flux-Py API")
    review_service.stop_background_sync()
    logger.info("Background services stopped")

app = FastAPI(
    title="Flux-Py API",
    description="FastAPI implementation of flex-backend",
    version=settings.API_VERSION,
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)


# Exception handlers
# Exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors"""
    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"]
        })
    
    return JSONResponse(
        status_code=400,
        content=ResponseUtils.error("Validation failed", 400, errors)
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    logger.error("Unhandled exception", error=str(exc), path=request.url.path)
    return JSONResponse(
        status_code=500,
        content=ResponseUtils.error("Internal server error", 500)
    )


# Include routers
app.include_router(health_routes.router)
app.include_router(auth_routes.router, prefix=settings.API_PREFIX)
app.include_router(review_routes.router, prefix=settings.API_PREFIX)
app.include_router(dashboard_routes.router, prefix=settings.API_PREFIX)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to Flux-Py API",
        "version": settings.API_VERSION,
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.ENVIRONMENT == "development"
    )
