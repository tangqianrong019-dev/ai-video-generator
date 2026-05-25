from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


# --- Auth ---
class UserRegister(BaseModel):
    username: str
    email: str
    password: str


class UserLogin(BaseModel):
    username: str
    password: str


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    is_admin: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserOut


# --- Video ---
class VideoGenerate(BaseModel):
    prompt: str
    style: str = "写实"
    width: int = 1920
    height: int = 1080
    duration: int = 5


class VideoOut(BaseModel):
    id: int
    user_id: int
    prompt: str
    style: str
    width: int
    height: int
    duration: int
    status: str
    video_url: str
    created_at: datetime

    model_config = {"from_attributes": True}


class VideoUpdate(BaseModel):
    status: Optional[str] = None
    video_url: Optional[str] = None


# --- V2 Smart Video ---
class VideoGenerateV2(BaseModel):
    topic: str
    style: str = "写实"
    width: int = 1920
    height: int = 1080
    duration: int = 0  # 0 = auto, >0 = target duration in seconds
