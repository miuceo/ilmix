from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.schemas.review import ReviewCreate, ReviewResponse
from app.crud import review as crud_review, course as crud_course
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter(tags=["Reviews"])


@router.get("/courses/{course_id}/reviews", response_model=List[ReviewResponse])
async def get_reviews_for_course(
    course_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get all reviews for a course."""
    course = await crud_course.get_course_by_id(db, course_id, load_relations=False)
    if not course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")

    reviews = await crud_review.get_course_reviews(db, course_id)
    results = []
    for r in reviews:
        resp = ReviewResponse.model_validate(r)
        resp.user_name = r.user.full_name if r.user else None
        results.append(resp)
    return results


@router.post(
    "/courses/{course_id}/reviews",
    response_model=ReviewResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_course_review(
    course_id: int,
    review_in: ReviewCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Add or update a review for a course (Authenticated users)."""
    course = await crud_course.get_course_by_id(db, course_id, load_relations=False)
    if not course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")

    review = await crud_review.create_review(db, current_user.id, course_id, review_in)
    resp = ReviewResponse.model_validate(review)
    resp.user_name = current_user.full_name
    return resp
