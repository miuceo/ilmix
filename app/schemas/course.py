from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field
from app.schemas.category import CategoryResponse
from app.schemas.lesson import LessonItemResponse


class InstructorSummary(BaseModel):
    id: int
    full_name: str
    email: str

    model_config = ConfigDict(from_attributes=True)


class CourseBase(BaseModel):
    title: str = Field(..., min_length=2, max_length=255)
    slug: Optional[str] = Field(default=None, max_length=280)
    description: Optional[str] = None
    price: Optional[Decimal] = Field(default=None, ge=0)
    thumbnail_url: Optional[str] = Field(default=None, max_length=1024)
    category_id: int
    is_published: bool = Field(default=False)


class CourseCreate(CourseBase):
    pass


class CourseUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=2, max_length=255)
    slug: Optional[str] = Field(default=None, max_length=280)
    description: Optional[str] = None
    price: Optional[Decimal] = Field(default=None, ge=0)
    thumbnail_url: Optional[str] = Field(default=None, max_length=1024)
    category_id: Optional[int] = None
    is_published: Optional[bool] = None


class CourseResponse(BaseModel):
    id: int
    title: str
    slug: str
    description: Optional[str] = None
    price: Optional[Decimal] = None
    thumbnail_url: Optional[str] = None
    category_id: int
    instructor_id: int
    is_published: bool
    created_at: datetime
    instructor: Optional[InstructorSummary] = None
    category: Optional[CategoryResponse] = None
    total_lessons: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)


class CourseDetailResponse(CourseResponse):
    lessons: List[LessonItemResponse] = []
    is_enrolled: bool = False
    progress_percentage: Optional[float] = None

    model_config = ConfigDict(from_attributes=True)


class CourseEnrolledResponse(BaseModel):
    id: int
    title: str
    slug: str
    description: Optional[str] = None
    thumbnail_url: Optional[str] = None
    instructor: Optional[InstructorSummary] = None
    category: Optional[CategoryResponse] = None
    enrolled_at: datetime
    total_lessons: int
    completed_lessons: int
    progress_percentage: float

    model_config = ConfigDict(from_attributes=True)


class PaginatedCoursesResponse(BaseModel):
    items: List[CourseResponse]
    total: int
    page: int
    limit: int
    pages: int
