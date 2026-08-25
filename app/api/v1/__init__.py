from fastapi import APIRouter
from app.api.v1 import (
    auth,
    categories,
    courses,
    lessons,
    enrollment,
    progress,
    reviews,
)

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(categories.router)
api_router.include_router(courses.router)
api_router.include_router(lessons.router)
api_router.include_router(enrollment.router)
api_router.include_router(progress.router)
api_router.include_router(reviews.router)

__all__ = ["api_router"]
