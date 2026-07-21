# Review schemas

from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from datetime import datetime

class ReviewBase(BaseModel):
    game_id: int = Field(..., description="ID of the game being reviewed")
    comment: str = Field(..., description="Content of the review")
    user_rating: int = Field(..., ge=1, le=5, description="Rating given by the user, from 1 to 5")


class ReviewCreate(ReviewBase):
    pass

class ReviewUpdate(BaseModel):
    comment: Optional[str] = Field(None, description="Content of the review")
    user_rating: Optional[int] = Field(None, ge=1, le=5, description="Rating given by the user, from 1 to 5")

class ReviewOut(ReviewBase):
    id: int = Field(..., description="Unique ID of the review")
    user_id: int = Field(..., description="ID of the user who wrote the review")
    created_at: datetime = Field(..., description="Timestamp when the review was created")
    updated_at: Optional[datetime] = Field(None, description="Timestamp when the review was last updated")

    model_config = ConfigDict(from_attributes=True)
