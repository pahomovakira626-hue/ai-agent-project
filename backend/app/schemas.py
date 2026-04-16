from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional
from enum import Enum

class TaskStatusEnum(str, Enum):
    pending = "pending"
    processing = "processing"
    completed = "completed"
    failed = "failed"

class TaskCreate(BaseModel):
    input_text: str = Field(..., min_length=1, max_length=5000)
    
    @validator('input_text')
    def validate_input(cls, v):
        if not v.strip():
            raise ValueError('Input text cannot be empty')
        return v.strip()

class TaskResponse(BaseModel):
    id: int
    input_text: str
    status: TaskStatusEnum
    result: Optional[str] = None
    error: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., max_length=100)
    password: str = Field(..., min_length=6)
    role: str = "pedagog"

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    role: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
