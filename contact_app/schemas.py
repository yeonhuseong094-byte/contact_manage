# schemas.py
from pydantic import BaseModel, Field, field_validator
import re
from typing import List

# --- User Schemas ---
class UserCreate(BaseModel):
    username: str = Field(..., min_length=4, max_length=20)
    password: str = Field(..., min_length=4, max_length=20)

    @field_validator('username')
    @classmethod
    def validate_username(cls, v: str) -> str:
        if not re.match(r"^[a-z0-9]{4,20}$", v):
            raise ValueError("Username must be 4-20 characters, lowercase letters and numbers only.")
        return v

class UserResponse(BaseModel):
    id: int
    username: str

    class Config:
        from_attributes = True

# --- Category Schemas ---
class CategoryCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=10)

class CategoryResponse(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True

# --- Contact Schemas ---
class ContactCreate(BaseModel):
    category_id: int
    name: str = Field(..., min_length=1, max_length=5)
    phone: str = Field(..., min_length=11, max_length=11)
    address: str = Field(..., min_length=1, max_length=100)

    @field_validator('phone')
    @classmethod
    def validate_phone(cls, v: str) -> str:
        if not re.match(r"^010\d{8}$", v):
            raise ValueError("Phone number must start with 010 and consist of 11 digits.")
        return v

class ContactResponse(BaseModel):
    id: int
    category_id: int
    category_name: str
    name: str
    phone: str
    address: str

    class Config:
        from_attributes = True

class ContactListResponse(BaseModel):
    total: int
    items: List[ContactResponse]