from fastapi import APIRouter
from app.services.review_service import review_service
from app.utils import ResponseUtils, logger
from datetime import datetime


router = APIRouter(tags=["Dashboard", "Form Data"])


@router.get("/dashboard/stats", response_model=dict)
async def get_dashboard_stats():
    """Get dashboard statistics"""
    try:
        stats = review_service.get_dashboard_stats()
        
        logger.info("Dashboard stats retrieved successfully", 
                   totalReviews=stats.totalReviews, 
                   endpoint="/dashboard/stats")
        
        return ResponseUtils.success("Dashboard statistics retrieved successfully", stats.dict())
        
    except Exception as e:
        logger.error("Failed to get dashboard stats", error=str(e), endpoint="/dashboard/stats")
        return ResponseUtils.error("Failed to retrieve dashboard statistics", 500)



@router.get("/form/dropdowns", response_model=dict)
async def get_form_dropdowns():
    try:
        form_data = {
            "statuses": [
                {
                    "value": "pending",
                    "label": "Pending Review",
                    "description": "Review is awaiting manager approval",
                    "color": "#ff9800",
                    "icon": "schedule",
                    "sortOrder": 1,
                    "isActive": True,
                    "permissions": ["view", "update"]
                },
                {
                    "value": "approved",
                    "label": "Approved",
                    "description": "Review has been approved by manager",
                    "color": "#2196f3",
                    "icon": "check_circle",
                    "sortOrder": 2,
                    "isActive": True,
                    "permissions": ["view", "update", "publish"]
                },
                {
                    "value": "published",
                    "label": "Published",
                    "description": "Review is live on the website",
                    "color": "#4caf50",
                    "icon": "visibility",
                    "sortOrder": 3,
                    "isActive": True,
                    "permissions": ["view", "unpublish"]
                },
                {
                    "value": "rejected",
                    "label": "Rejected",
                    "description": "Review has been rejected",
                    "color": "#f44336",
                    "icon": "cancel",
                    "sortOrder": 4,
                    "isActive": True,
                    "permissions": ["view", "reapprove"]
                },
                {
                    "value": "flagged",
                    "label": "Flagged",
                    "description": "Review requires attention",
                    "color": "#ff5722",
                    "icon": "flag",
                    "sortOrder": 5,
                    "isActive": True,
                    "permissions": ["view", "update", "resolve"]
                }
            ],
            "metadata": {
                "totalCount": 5,
                "activeCount": 5,
                "lastUpdated": datetime.now().isoformat()
            }
        }
        
        logger.info("Form dropdown data retrieved successfully", 
                   endpoint="/form/dropdowns", 
                   statusCount=len(form_data["statuses"]))
        
        return {
            "status": "success",
            "data": form_data
        }
        
    except Exception as e:
        logger.error("Failed to get form dropdown data", error=str(e), endpoint="/form/dropdowns")
        return {
            "status": "error",
            "message": "Failed to retrieve form dropdown data"
        }



@router.get("/channels", response_model=dict)
async def get_channels():
    try:
        reviews = review_service.get_reviews()
        
        # Extract unique channels from reviews
        channel_map = {}
        
        for review in reviews:
            if review.channel:
                if review.channel in channel_map:
                    channel_map[review.channel]["count"] += 1
                    review_date = datetime.fromisoformat(review.submittedAt.replace(" ", "T"))
                    last_review_date = datetime.fromisoformat(channel_map[review.channel]["lastReview"])
                    if review_date > last_review_date:
                        channel_map[review.channel]["lastReview"] = review.submittedAt
                else:
                    channel_map[review.channel] = {
                        "count": 1,
                        "lastReview": review.submittedAt
                    }
        
        channels = [
            {
                "value": channel.lower().replace(" ", "_"),
                "label": channel,
                "count": data["count"],
                "lastReview": data["lastReview"],
                "isActive": True
            }
            for channel, data in sorted(channel_map.items(), key=lambda x: x[1]["count"], reverse=True)
        ]
        
        logger.info("Channels dropdown data retrieved successfully",
                   endpoint="/channels",
                   channelCount=len(channels),
                   totalReviews=len(reviews))
        
        return {
            "status": "success",
            "data": {
                "channels": channels,
                "totalChannels": len(channels),
                "totalReviews": len(reviews),
                "lastUpdated": datetime.now().isoformat()
            }
        }
        
    except Exception as e:
        logger.error("Failed to get channels dropdown data", error=str(e), endpoint="/channels")
        return {
            "status": "error",
            "message": "Failed to retrieve channels dropdown data"
        }




@router.get("/properties", response_model=dict)
async def get_properties():
    """Get properties dropdown data"""
    try:
        reviews = review_service.get_reviews()
        
        # Extract unique properties from reviews
        property_map = {}
        
        for review in reviews:
            if review.listingName:
                if review.listingName in property_map:
                    prop_data = property_map[review.listingName]
                    prop_data["count"] += 1
                    if review.channel:
                        prop_data["channels"].add(review.channel)
                    if review.rating:
                        prop_data["totalRating"] += review.rating
                        prop_data["averageRating"] = prop_data["totalRating"] / prop_data["count"]
                    
                    review_date = datetime.fromisoformat(review.submittedAt.replace(" ", "T"))
                    last_review_date = datetime.fromisoformat(prop_data["lastReview"])
                    if review_date > last_review_date:
                        prop_data["lastReview"] = review.submittedAt
                else:
                    property_map[review.listingName] = {
                        "count": 1,
                        "channels": {review.channel} if review.channel else set(),
                        "lastReview": review.submittedAt,
                        "averageRating": review.rating if review.rating else 0,
                        "totalRating": review.rating if review.rating else 0
                    }
        
        properties = [
            {
                "value": prop_name.lower().replace(" ", "_").replace("-", "_"),
                "label": prop_name,
                "listingName": prop_name,
                "count": data["count"],
                "channels": list(data["channels"]),
                "averageRating": round(data["averageRating"], 1),
                "lastReview": data["lastReview"],
                "isActive": True
            }
            for prop_name, data in sorted(property_map.items(), key=lambda x: x[1]["count"], reverse=True)
        ]
        
        logger.info("Properties dropdown data retrieved successfully",
                   endpoint="/properties",
                   propertyCount=len(properties),
                   totalReviews=len(reviews))
        
        return {
            "status": "success",
            "data": {
                "properties": properties,
                "totalProperties": len(properties),
                "totalReviews": len(reviews),
                "lastUpdated": datetime.now().isoformat()
            }
        }
        
    except Exception as e:
        logger.error("Failed to get properties dropdown data", error=str(e), endpoint="/properties")
        return {
            "status": "error",
            "message": "Failed to retrieve properties dropdown data"
        }


@router.get("/hello", response_model=dict)


@router.get("/hello", response_model=dict)
async def hello(name: str = None):
    data = {
        "message": message,
        "timestamp": datetime.now().isoformat()
    }
    
    return ResponseUtils.success("Hello message retrieved successfully", data)


@router.get("/status", response_model=dict)


@router.get("/status", response_model=dict)
async def status():
    status_data = {
        "message": "Flux-Py API is running",
        "timestamp": datetime.now().isoformat(),
        "version": settings.API_VERSION,
        "environment": settings.ENVIRONMENT
    }
    
    return ResponseUtils.success("API status retrieved successfully", status_data)
