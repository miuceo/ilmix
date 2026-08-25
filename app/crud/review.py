from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, desc
from sqlalchemy.orm import selectinload
from app.models.review import Review
from app.schemas.review import ReviewCreate


async def create_review(
    db: AsyncSession,
    user_id: int,
    course_id: int,
    review_in: ReviewCreate
) -> Review:
    # Check if user already reviewed
    query = select(Review).where(
        and_(
            Review.user_id == user_id,
            Review.course_id == course_id,
        )
    )
    res = await db.execute(query)
    existing = res.scalar_one_or_none()
    if existing:
        existing.rating = review_in.rating
        existing.comment = review_in.comment
        await db.commit()
        await db.refresh(existing)
        return existing

    review = Review(
        user_id=user_id,
        course_id=course_id,
        rating=review_in.rating,
        comment=review_in.comment,
    )
    db.add(review)
    await db.commit()
    await db.refresh(review)
    return review


async def get_course_reviews(
    db: AsyncSession,
    course_id: int
) -> List[Review]:
    query = (
        select(Review)
        .where(Review.course_id == course_id)
        .options(selectinload(Review.user))
        .order_by(desc(Review.created_at))
    )
    result = await db.execute(query)
    return list(result.scalars().all())
