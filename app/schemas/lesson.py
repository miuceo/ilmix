from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class LessonBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    video_url: str = Field(..., min_length=1, max_length=1024)
    order_index: int = Field(default=1, ge=1)
    duration_seconds: Optional[int] = Field(default=None, ge=0)
    is_preview: bool = Field(default=False)


class LessonCreate(LessonBase):
    pass


class LessonUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=255)
    video_url: Optional[str] = Field(default=None, min_length=1, max_length=1024)
    order_index: Optional[int] = Field(default=None, ge=1)
    duration_seconds: Optional[int] = Field(default=None, ge=0)
    is_preview: Optional[bool] = Field(default=None)


class LessonResponse(BaseModel):
    id: int
    course_id: int
    title: str
    video_url: str
    order_index: int
    duration_seconds: Optional[int] = None
    is_preview: bool

    model_config = ConfigDict(from_attributes=True)


class LessonItemResponse(BaseModel):
    id: int
    course_id: int
    title: str
    video_url: Optional[str] = None
    order_index: int
    duration_seconds: Optional[int] = None
    is_preview: bool
    is_completed: Optional[bool] = None

    model_config = ConfigDict(from_attributes=True)
