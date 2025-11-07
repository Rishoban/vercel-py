import httpx
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from app.models import Review, DashboardStats, HostawayAuthResponse, ReviewCategory
from app.config import settings
from app.utils import logger
import asyncio


class ReviewSyncService:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ReviewSyncService, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._initialized = True
        self.reviews: List[Review] = []
        self.access_token: Optional[str] = None
        self.token_expiry_time: float = 0
        self.sync_task: Optional[asyncio.Task] = None
        
        # Mock reviews data
        self.mock_reviews = [
            Review(
                id=7453,
                type="host-to-guest",
                status="published",
                rating=None,
                publicReview="Shane and family are wonderful! Would definitely host again :)",
                reviewCategory=[
                    ReviewCategory(category="cleanliness", rating=10),
                    ReviewCategory(category="communication", rating=10),
                    ReviewCategory(category="respect_house_rules", rating=10)
                ],
                submittedAt="2024-08-21 22:45:14",
                guestName="Shane Finkelstein",
                listingName="2B N1 A - 29 Shoreditch Heights",
                propertyId="prop_001",
                channel="airbnb",
                isSelectedForWebsite=True
            ),
            Review(
                id=7454,
                type="guest-to-host",
                status="pending",
                rating=4,
                publicReview="Great location and clean apartment. Host was very responsive. Minor issue with Wi-Fi but overall excellent stay.",
                reviewCategory=[
                    ReviewCategory(category="cleanliness", rating=9),
                    ReviewCategory(category="communication", rating=10),
                    ReviewCategory(category="location", rating=10),
                    ReviewCategory(category="wifi", rating=6)
                ],
                submittedAt="2024-10-15 14:30:22",
                guestName="Emma Thompson",
                listingName="1B S2 B - 15 Camden Lock",
                propertyId="prop_002",
                channel="booking",
                isSelectedForWebsite=False,
                flaggedIssues=["wifi"]
            ),
            Review(
                id=7455,
                type="guest-to-host",
                status="approved",
                rating=5,
                publicReview="Absolutely perfect! The apartment exceeded expectations. Everything was spotless and the host went above and beyond.",
                reviewCategory=[
                    ReviewCategory(category="cleanliness", rating=10),
                    ReviewCategory(category="communication", rating=10),
                    ReviewCategory(category="location", rating=9),
                    ReviewCategory(category="value", rating=9)
                ],
                submittedAt="2024-10-20 09:15:33",
                guestName="Michael Chen",
                listingName="3B E1 C - 42 Canary Wharf Tower",
                propertyId="prop_003",
                channel="direct",
                isSelectedForWebsite=True
            ),
            Review(
                id=7456,
                type="guest-to-host",
                status="published",
                rating=2,
                publicReview="Location was good but had several issues. Heating wasn't working properly and cleanliness was below standard.",
                reviewCategory=[
                    ReviewCategory(category="cleanliness", rating=4),
                    ReviewCategory(category="communication", rating=8),
                    ReviewCategory(category="location", rating=9),
                    ReviewCategory(category="heating", rating=2)
                ],
                submittedAt="2024-09-28 16:45:11",
                guestName="Sarah Wilson",
                listingName="2B N1 A - 29 Shoreditch Heights",
                propertyId="prop_001",
                channel="airbnb",
                isSelectedForWebsite=False,
                flaggedIssues=["cleanliness", "heating"]
            ),
            Review(
                id=7457,
                type="guest-to-host",
                status="approved",
                rating=4,
                publicReview="Nice place in great location. Check-in was smooth and host was helpful. Would stay again!",
                reviewCategory=[
                    ReviewCategory(category="cleanliness", rating=8),
                    ReviewCategory(category="communication", rating=9),
                    ReviewCategory(category="location", rating=10),
                    ReviewCategory(category="checkin", rating=9)
                ],
                submittedAt="2024-11-01 11:20:45",
                guestName="David Rodriguez",
                listingName="1B S2 B - 15 Camden Lock",
                propertyId="prop_002",
                channel="google",
                isSelectedForWebsite=True
            )
        ]
        
        self.initialize_reviews()
    
    def initialize_reviews(self):
        """Initialize reviews cache with mock data"""
        self.reviews = self.mock_reviews.copy()
        logger.info("Initialized reviews cache with mock data", count=len(self.reviews))
    
    async def authenticate(self) -> str:
        """Authenticate with Hostaway API"""
        try:
            # Check if token is still valid (with 1 hour buffer)
            now = datetime.now().timestamp()
            if self.access_token and self.token_expiry_time > now + 3600:
                return self.access_token
            
            logger.info("Authenticating with Hostaway API")
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    settings.HOSTAWAY_AUTH_URL,
                    data={
                        "grant_type": "client_credentials",
                        "client_id": settings.HOSTAWAY_CLIENT_ID,
                        "client_secret": settings.HOSTAWAY_CLIENT_SECRET,
                        "scope": "general"
                    },
                    headers={"Content-Type": "application/x-www-form-urlencoded"}
                )
                
                response.raise_for_status()
                auth_data = response.json()
                
                self.access_token = auth_data["access_token"]
                self.token_expiry_time = now + auth_data["expires_in"]
                
                logger.info("Successfully authenticated with Hostaway API", expiresIn=auth_data["expires_in"])
                return self.access_token
                
        except Exception as e:
            logger.error("Failed to authenticate with Hostaway API", error=str(e))
            raise Exception(f"Authentication failed: {str(e)}")
    
    async def fetch_reviews(self) -> List[Review]:
        """Fetch reviews from Hostaway API"""
        try:
            token = await self.authenticate()
            
            logger.info("Fetching reviews from Hostaway API")
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    settings.HOSTAWAY_REVIEWS_URL,
                    headers={
                        "Authorization": f"Bearer {token}",
                        "Content-Type": "application/json"
                    }
                )
                
                response.raise_for_status()
                data = response.json()
                
                logger.info("Successfully fetched reviews from Hostaway API", 
                          count=len(data.get("result", [])), 
                          status=data.get("status"))
                
                return [Review(**review) for review in data.get("result", [])]
                
        except Exception as e:
            logger.error("Failed to fetch reviews from Hostaway API", error=str(e))
            raise Exception(f"Failed to fetch reviews: {str(e)}")
    
    async def sync_reviews(self):
        """Sync reviews from Hostaway API"""
        try:
            logger.info("Starting review sync process", currentCount=len(self.reviews))
            
            new_reviews = await self.fetch_reviews()
            
            if new_reviews:
                # Merge new reviews with existing ones, avoiding duplicates
                existing_ids = {review.id for review in self.reviews}
                unique_new_reviews = [review for review in new_reviews if review.id not in existing_ids]
                
                if unique_new_reviews:
                    self.reviews.extend(unique_new_reviews)
                    logger.info("Successfully synced new reviews", 
                              newReviews=len(unique_new_reviews), 
                              totalReviews=len(self.reviews))
                else:
                    logger.info("No new reviews to sync")
            else:
                logger.info("No reviews returned from API")
                
        except Exception as e:
            logger.error("Review sync process failed", error=str(e))
    
    def get_reviews(self) -> List[Review]:
        """Get all reviews from cache"""
        return self.reviews.copy()
    
    def get_review_by_id(self, review_id: int) -> Optional[Review]:
        """Get a specific review by ID"""
        for review in self.reviews:
            if review.id == review_id:
                return review
        return None
    
    def get_review_stats(self) -> Dict[str, Any]:
        """Get review statistics"""
        by_status = {}
        for review in self.reviews:
            by_status[review.status] = by_status.get(review.status, 0) + 1
        
        # Ensure required status counts are always present
        for status in ["approved", "pending", "published"]:
            if status not in by_status:
                by_status[status] = 0
        
        return {
            "total": len(self.reviews),
            "byStatus": by_status,
            "lastSync": datetime.now().isoformat()
        }
    
    async def manual_sync(self) -> Dict[str, Any]:
        """Manually trigger review sync"""
        try:
            await self.sync_reviews()
            return {
                "success": True,
                "stats": self.get_review_stats()
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def update_review_status(self, review_id: int, status: str, reason: Optional[str] = None) -> Dict[str, Any]:
        """Update review status"""
        try:
            review_index = None
            for i, review in enumerate(self.reviews):
                if review.id == review_id:
                    review_index = i
                    break
            
            if review_index is None:
                return {
                    "success": False,
                    "error": "Review not found"
                }
            
            old_status = self.reviews[review_index].status
            
            # Update the review
            review_dict = self.reviews[review_index].dict()
            review_dict["status"] = status
            review_dict["updatedAt"] = datetime.now().isoformat()
            if reason:
                review_dict["rejectionReason"] = reason
            
            self.reviews[review_index] = Review(**review_dict)
            
            logger.info("Review status updated", 
                       reviewId=review_id, 
                       oldStatus=old_status, 
                       newStatus=status, 
                       reason=reason)
            
            return {
                "success": True,
                "review": self.reviews[review_index]
            }
            
        except Exception as e:
            logger.error("Failed to update review status", reviewId=review_id, status=status, error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_dashboard_stats(self) -> DashboardStats:
        """Get dashboard statistics"""
        total_reviews = len(self.reviews)
        
        # Calculate average rating
        reviews_with_rating = [r for r in self.reviews if r.rating is not None]
        average_rating = round(sum(r.rating for r in reviews_with_rating) / len(reviews_with_rating), 1) if reviews_with_rating else 0
        
        # Count reviews by status
        status_counts = {}
        for review in self.reviews:
            status_counts[review.status] = status_counts.get(review.status, 0) + 1
        
        pending_reviews = status_counts.get("pending", 0) + status_counts.get("approved", 0)
        published_reviews = status_counts.get("published", 0)
        
        # Count flagged issues
        flagged_issues = sum(1 for review in self.reviews if review.flaggedIssues and len(review.flaggedIssues) > 0)
        
        # Count unique properties
        unique_properties = len(set(review.propertyId for review in self.reviews if review.propertyId))
        
        return DashboardStats(
            totalReviews=total_reviews,
            averageRating=average_rating,
            pendingReviews=pending_reviews,
            publishedReviews=published_reviews,
            flaggedIssues=flagged_issues,
            propertiesCount=unique_properties
        )
    
    async def start_background_sync(self):
        """Start background sync task"""
        async def sync_loop():
            while True:
                try:
                    await self.sync_reviews()
                except Exception as e:
                    logger.error("Scheduled review sync failed", error=str(e))
                
                # Wait 4 hours before next sync
                await asyncio.sleep(4 * 60 * 60)
        
        # Run initial sync
        try:
            await self.sync_reviews()
        except Exception as e:
            logger.error("Initial review sync failed", error=str(e))
        
        # Start background task
        self.sync_task = asyncio.create_task(sync_loop())
        logger.info("Background review sync started - running every 4 hours")
    
    def stop_background_sync(self):
        """Stop background sync task"""
        if self.sync_task:
            self.sync_task.cancel()
            self.sync_task = None
            logger.info("Background review sync stopped")


# Singleton instance
review_service = ReviewSyncService()
