from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator
from typing import Optional

class UserBase(BaseModel):
    username: str = Field(..., example="john_doe")
    email: EmailStr = Field(..., example="john_doe@example.com")
    bio: Optional[str] = Field(None, example="Avid gamer and tech enthusiast.")
    age: Optional[int] = Field(None, ge=0)
    avatar_url: Optional[str] = Field(None, example="http://example.com/avatar.jpg")
    is_active: bool = Field(default=True, example=True)
    name: str = Field(..., example="John")
    surname: str = Field(..., example="Doe")

class UserCreate(UserBase):
    password: str = Field(..., min_length=8, example="securepassword123")
    confirm_password: str = Field(..., min_length=8, example="securepassword123")

    @model_validator(mode="after")
    def passwords_match(self):
        if self.password != self.confirm_password:
            raise ValueError("Le password non coincidono")
        return self

class UserUpdate(BaseModel):
    name: Optional[str] = None
    surname: Optional[str] = None
    bio: Optional[str] = None
    age: Optional[int] = Field(None, ge=0)
    avatar_url: Optional[str] = None

class UserOut(UserBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
