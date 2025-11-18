"""
Database Schemas for HikeIt

Each Pydantic model represents a MongoDB collection. The collection name
is the lowercase of the class name (e.g., Route -> "route").
"""

from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List
from datetime import datetime

class User(BaseModel):
    """
    Hikers using the platform
    Collection: "user"
    """
    name: str = Field(..., description="Full name")
    email: str = Field(..., description="Email address")
    experience_level: str = Field(
        "beginner", description="beginner | intermediate | advanced"
    )
    avatar_url: Optional[HttpUrl] = Field(None, description="Profile picture URL")
    preferred_language: str = Field("es", description="UI language preference")

class Route(BaseModel):
    """
    Hiking routes catalog
    Collection: "route"
    """
    name: str = Field(..., description="Route name")
    description: Optional[str] = Field(None, description="Summary and highlights")
    difficulty: str = Field(..., description="easy | moderate | hard | expert")
    distance_km: float = Field(..., ge=0, description="Total distance in km")
    elevation_gain_m: float = Field(..., ge=0, description="Total ascent in meters")
    region: Optional[str] = Field(None, description="Region or mountain range")
    coordinates: Optional[List[List[float]]] = Field(
        None, description="Polyline as list of [lat, lon] pairs"
    )

class Activity(BaseModel):
    """
    Completed or planned activities
    Collection: "activity"
    """
    user_id: str = Field(..., description="User identifier")
    route_id: Optional[str] = Field(None, description="Related route identifier")
    date: Optional[datetime] = Field(None, description="Planned or actual date")
    distance_km: Optional[float] = Field(None, ge=0)
    duration_min: Optional[int] = Field(None, ge=0)
    elevation_gain_m: Optional[float] = Field(None, ge=0)
    max_altitude_m: Optional[float] = Field(None, ge=0)
    intensity: Optional[str] = Field(None, description="low | medium | high")
    notes: Optional[str] = Field(None, description="Free-form notes")

class Achievement(BaseModel):
    """
    Badges and milestones
    Collection: "achievement"
    """
    user_id: str
    key: str = Field(..., description="Unique achievement key")
    title: str
    description: Optional[str] = None
    unlocked_at: Optional[datetime] = None

class SosEvent(BaseModel):
    """
    SOS events triggered by users
    Collection: "sosevent"
    """
    user_id: str
    lat: float
    lon: float
    note: Optional[str] = None
    status: str = Field("open", description="open | acknowledged | resolved")
