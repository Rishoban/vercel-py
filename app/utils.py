from typing import Optional, Any, Dict
import logging
import sys
from datetime import datetime


class ResponseUtils:
    @staticmethod
    def success(message: str, data: Optional[Any] = None, pagination: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Create a successful API response"""
        response = {
            "success": True,
            "message": message
        }
        if data is not None:
            response["data"] = data
        if pagination is not None:
            response["pagination"] = pagination
        return response
    
    @staticmethod
    def error(message: str, status_code: Optional[int] = None, validation_errors: Optional[Any] = None) -> Dict[str, Any]:
        """Create an error API response"""
        response = {
            "success": False,
            "message": message
        }
        if status_code is not None:
            response["error"] = str(status_code)
        if validation_errors is not None:
            response["validationErrors"] = validation_errors
        return response
    
    @staticmethod
    def paginate(page: int, limit: int, total: int) -> Dict[str, Any]:
        """Create pagination metadata"""
        import math
        total_pages = math.ceil(total / limit) if total > 0 else 0
        return {
            "page": page,
            "limit": limit,
            "total": total,
            "pages": total_pages,
            "hasNext": page < total_pages,
            "hasPrev": page > 1
        }


class Logger:
    def __init__(self, name: str = "flux-py"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
        
        # Create console handler with formatting
        handler = logging.StreamHandler(sys.stdout)
        handler.setLevel(logging.INFO)
        
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        
        if not self.logger.handlers:
            self.logger.addHandler(handler)
    
    def info(self, message: str, **kwargs):
        """Log info message with optional metadata"""
        if kwargs:
            message = f"{message} - {kwargs}"
        self.logger.info(message)
    
    def error(self, message: str, **kwargs):
        """Log error message with optional metadata"""
        if kwargs:
            message = f"{message} - {kwargs}"
        self.logger.error(message)
    
    def warn(self, message: str, **kwargs):
        """Log warning message with optional metadata"""
        if kwargs:
            message = f"{message} - {kwargs}"
        self.logger.warning(message)
    
    def debug(self, message: str, **kwargs):
        """Log debug message with optional metadata"""
        if kwargs:
            message = f"{message} - {kwargs}"
        self.logger.debug(message)


logger = Logger()
