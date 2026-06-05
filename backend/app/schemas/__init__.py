from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime


# User Schemas
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str = Field(..., min_length=6)


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    profile_picture: Optional[str] = None
    status: Optional[str] = None


class UserResponse(UserBase):
    id: int
    profile_picture: Optional[str]
    status: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class UserProfileResponse(UserResponse):
    pass


# Message Schemas
class MessageBase(BaseModel):
    content: str = Field(..., min_length=1)
    is_encrypted: bool = True


class MessageCreate(MessageBase):
    receiver_id: Optional[int] = None
    group_id: Optional[int] = None


class MessageResponse(MessageBase):
    id: int
    sender_id: int
    receiver_id: Optional[int]
    group_id: Optional[int]
    is_read: bool
    created_at: datetime
    sender: UserResponse

    class Config:
        from_attributes = True


class MessageUpdateRead(BaseModel):
    is_read: bool


# Contact Schemas
class ContactAdd(BaseModel):
    contact_id: int


class ContactResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: Optional[str]
    profile_picture: Optional[str]
    status: str

    class Config:
        from_attributes = True


# Group Schemas
class GroupBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None


class GroupCreate(GroupBase):
    pass


class GroupUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    group_picture: Optional[str] = None


class GroupResponse(GroupBase):
    id: int
    created_by: int
    group_picture: Optional[str]
    created_at: datetime
    members: List[UserResponse] = []

    class Config:
        from_attributes = True


class GroupDetailResponse(GroupResponse):
    messages: List[MessageResponse] = []


# Authentication Schemas
class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class TokenData(BaseModel):
    user_id: Optional[int] = None


# Encryption Schemas
class EncryptedMessage(BaseModel):
    encrypted_content: str
    iv: str  # Initialization Vector


class DecryptedMessage(BaseModel):
    content: str
