from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from app.models import Review, RejectReviewRequest
from app.services.review_service import review_service
from app.utils import ResponseUtils, logger
from datetime import datetime


router = APIRouter(prefix="/reviews", tags=["Reviews"])


@router.get("", response_model=dict)
async def get_reviews(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    sortBy: str = Query("submittedAt"),
    sortOrder: str = Query("desc"),
    status: Optional[str] = Query(None),
    channel: Optional[str] = Query(None)
):
    """Get all reviews from cache with pagination"""
    try:
        all_reviews = review_service.get_reviews()
        
        # Apply filters
        filtered_reviews = all_reviews
        if status:
            filtered_reviews = [r for r in filtered_reviews if r.status == status]
        if channel:
            filtered_reviews = [r for r in filtered_reviews if r.channel == channel]
        
        # Apply sorting
        reverse = sortOrder.lower() == "desc"
        
        if sortBy == "submittedAt":
            filtered_reviews.sort(
                key=lambda x: datetime.fromisoformat(x.submittedAt.replace(" ", "T")) if x.submittedAt else datetime.min,
                reverse=reverse
            )
        elif sortBy == "rating":
            filtered_reviews.sort(
                key=lambda x: x.rating if x.rating is not None else 0,
                reverse=reverse
            )
        elif sortBy == "guestName":
            filtered_reviews.sort(key=lambda x: (x.guestName or "").lower(), reverse=reverse)
        elif sortBy == "status":
            filtered_reviews.sort(key=lambda x: (x.status or "").lower(), reverse=reverse)
        
        # Apply pagination
        total = len(filtered_reviews)
        total_pages = (total + limit - 1) // limit
        offset = (page - 1) * limit
        paginated_reviews = filtered_reviews[offset:offset + limit]
        
        logger.info("Retrieved reviews from cache with pagination",
                   page=page, limit=limit, total=total, returned=len(paginated_reviews),
                   sortBy=sortBy, sortOrder=sortOrder, endpoint="/reviews")
        
        pagination = {
            "page": page,
            "limit": limit,
            "total": total,
            "pages": total_pages,
            "hasNext": page < total_pages,
            "hasPrev": page > 1
        }
        
        return ResponseUtils.success("Reviews retrieved successfully", {
            "reviews": [r.dict() for r in paginated_reviews],
            "pagination": pagination
        })
        
    except Exception as e:
        logger.error("Failed to retrieve reviews", error=str(e), endpoint="/reviews")
        raise HTTPException(status_code=500, detail="Failed to retrieve reviews")




@router.get("/stats", response_model=dict)
async def get_review_stats():
    """Get review statistics"""
    try:
        stats = review_service.get_review_stats()
        logger.info("Retrieved review statistics", total=stats["total"], endpoint="/reviews/stats")
        return ResponseUtils.success("Review statistics retrieved successfully", stats)
    except Exception as e:
        logger.error("Failed to retrieve review statistics", error=str(e), endpoint="/reviews/stats")
        raise HTTPException(status_code=500, detail="Failed to retrieve statistics")


@router.get("/{id}", response_model=dict)
async def get_review_by_id(id: int):
    """Get a specific review by ID"""
    try:
        review = review_service.get_review_by_id(id)
        
        if not review:
            raise HTTPException(status_code=404, detail="Review not found")
        
        logger.info("Retrieved review by ID", reviewId=id, endpoint="/reviews/:id")
        return ResponseUtils.success("Review retrieved successfully", review.dict())
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to retrieve review by ID", error=str(e), reviewId=id, endpoint="/reviews/:id")
        raise HTTPException(status_code=500, detail="Failed to retrieve review")
        logger.error("Failed to retrieve review by ID", error=str(e), reviewId=id, endpoint="/reviews/:id")
        raise HTTPException(status_code=500, detail="Failed to retrieve review")


@router.post("/sync", response_model=dict)
async def sync_reviews():
    """Manually trigger review sync"""
    try:
        logger.info("Manual review sync triggered", endpoint="/reviews/sync")
        result = await review_service.manual_sync()
        
        if result["success"]:
            return ResponseUtils.success("Review sync completed successfully", result["stats"])
        else:
            raise HTTPException(status_code=500, detail=f"Review sync failed: {result.get('error')}")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Manual review sync failed", error=str(e), endpoint="/reviews/sync")
        raise HTTPException(status_code=500, detail="Failed to sync reviews")


@router.patch("/{id}/approve", response_model=dict)
async def approve_review(id: int):
    """Approve a review"""
    try:
        result = review_service.update_review_status(id, "approved")
        
        if not result["success"]:
            raise HTTPException(status_code=404, detail=result.get("error", "Review not found"))
        
        logger.info("Review approved successfully", reviewId=id, endpoint="/reviews/:id/approve")
        return ResponseUtils.success("Review approved successfully", result["review"].dict())
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to approve review", error=str(e), reviewId=id, endpoint="/reviews/:id/approve")
        raise HTTPException(status_code=500, detail="Failed to approve review")


@router.patch("/{id}/publish", response_model=dict)
async def publish_review(id: int):
    """Publish a review"""
    try:
        result = review_service.update_review_status(id, "published")
        
        if not result["success"]:
            raise HTTPException(status_code=404, detail=result.get("error", "Review not found"))
        
        logger.info("Review published successfully", reviewId=id, endpoint="/reviews/:id/publish")
        return ResponseUtils.success("Review published successfully", result["review"].dict())
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to publish review", error=str(e), reviewId=id, endpoint="/reviews/:id/publish")
        raise HTTPException(status_code=500, detail="Failed to publish review")


@router.patch("/{id}/reject", response_model=dict)
async def reject_review(
    id: int,
    request: RejectReviewRequest
):
    """Reject a review"""
    try:
        result = review_service.update_review_status(id, "rejected", request.reason)
        
        if not result["success"]:
            raise HTTPException(status_code=404, detail=result.get("error", "Review not found"))
        
        logger.info("Review rejected successfully", reviewId=id, reason=request.reason, endpoint="/reviews/:id/reject")
        return ResponseUtils.success("Review rejected successfully", result["review"].dict())
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to reject review", error=str(e), reviewId=id, endpoint="/reviews/:id/reject")
        raise HTTPException(status_code=500, detail="Failed to reject review")
