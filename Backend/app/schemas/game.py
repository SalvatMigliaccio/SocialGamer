# app/schemas/game.py

from pydantic import BaseModel, ConfigDict, Field
from typing import Optional

class GameBase(BaseModel):
    name: str = Field(..., description="Name of the game")
    release_year: Optional[int] = Field(None, description="Year the game was released")
    cover_url: Optional[str] = Field(None, description="URL of the game's cover image")
    summary: Optional[str] = Field(None, description="Brief summary of the game")
    genre: Optional[str] = Field(None, description="Genre of the game")
    platform: Optional[str] = Field(None, description="Platform(s) the game is available on")
    metacritic_score: Optional[int] = Field(None, description="Metacritic score of the game")

class GameCreate(GameBase):
    rawg_id: int = Field(..., description="Unique identifier from RAWG API")
class GameUpdate(GameBase):
    rawg_id: Optional[int] = Field(None, description="RAWG ID if updated")
class GameOut(GameBase):
    id: int = Field(..., description="Unique ID from database")
    average_rating: Optional[float] = Field(None, description="Average user_rating across all reviews")
    review_count: int = Field(0, description="Number of reviews for this game")

    model_config = ConfigDict(from_attributes=True)
