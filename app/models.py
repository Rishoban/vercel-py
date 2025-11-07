from pydantic import BaseModel, Field
from typing import Optional, List, Any, Dict
from datetime import datetime
from enum import Enum


class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"
    MODERATOR = "moderator"


class JwtPayload(BaseModel):
    id: str
    email: str
    role: str


class LoginRequest(BaseModel):
    email: str = Field(..., description="User email address")
    password: str = Field(..., description="User password")


class AuthResponse(BaseModel):
    token: str
    refreshToken: str
    user: Dict[str, Any]
    expiresIn: int


class ReviewCategory(BaseModel):
    category: str
    rating: int


class Review(BaseModel):
    id: int
    type: str
    status: str
    rating: Optional[int] = None
    publicReview: str
    reviewCategory: List[ReviewCategory]
    submittedAt: str
    guestName: str
    listingName: str
    propertyId: Optional[str] = None
    channel: Optional[str] = None
    isSelectedForWebsite: Optional[bool] = False
    flaggedIssues: Optional[List[str]] = []
    updatedAt: Optional[str] = None
    rejectionReason: Optional[str] = None


class DashboardStats(BaseModel):
    totalReviews: int
    averageRating: float
    pendingReviews: int
    publishedReviews: int
    flaggedIssues: int
    propertiesCount: int


class ApiResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Any] = None
    error: Optional[str] = None
    validationErrors: Optional[Any] = None
    pagination: Optional[Dict[str, Any]] = None


class PaginationParams(BaseModel):
    page: int = Field(1, ge=1)
    limit: int = Field(10, ge=1, le=100)
    sortBy: str = Field("submittedAt")
    sortOrder: str = Field("desc")
    status: Optional[str] = None
    channel: Optional[str] = None


class StatusDropdown(BaseModel):
    value: str
    label: str
    description: str
    color: str
    icon: str
    sortOrder: int
    isActive: bool
    permissions: List[str]


class ChannelInfo(BaseModel):
    value: str
    label: str
    count: int
    lastReview: str
    isActive: bool


class PropertyInfo(BaseModel):
    value: str
    label: str
    listingName: str
    count: int
    channels: List[str]
    averageRating: float
    lastReview: str
    isActive: bool


class RejectReviewRequest(BaseModel):
    reason: Optional[str] = Field(None, max_length=500)


class HostawayAuthResponse(BaseModel):
    token_type: str
    expires_in: int
    access_token: str


class HostawayReviewsResponse(BaseModel):
    status: str
    result: List[Review]
    count: int
    offset: Optional[int] = None
