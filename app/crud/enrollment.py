from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload
from app.models.enrollment import Enrollment
from app.models.course import Course


async def is_user_enrolled(
    db: AsyncSession,
    user_id: int,
    course_id: int
) -> bool:
    query = select(Enrollment).where(
        and_(
            Enrollment.user_id == user_id,
            Enrollment.course_id == course_id,
        )
    )
    result = await db.execute(query)
    return result.scalar_one_or_none() is not None


async def enroll_user(
    db: AsyncSession,
    user_id: int,
    course_id: int
) -> Enrollment:
    existing = await is_user_enrolled(db, user_id, course_id)
    if existing:
        query = select(Enrollment).where(
            and_(
                Enrollment.user_id == user_id,
                Enrollment.course_id == course_id,
            )
        )
        res = await db.execute(query)
        return res.scalar_one()

    enrollment = Enrollment(user_id=user_id, course_id=course_id)
    db.add(enrollment)
    await db.commit()
    await db.refresh(enrollment)
    return enrollment


async def get_user_enrollments(
    db: AsyncSession,
    user_id: int
) -> List[Enrollment]:
    query = (
        select(Enrollment)
        .where(Enrollment.user_id == user_id)
        .options(
            selectinload(Enrollment.course).selectinload(Course.instructor),
            selectinload(Enrollment.course).selectinload(Course.category),
            selectinload(Enrollment.course).selectinload(Course.lessons),
        )
        .order_by(Enrollment.enrolled_at.desc())
    )
    result = await db.execute(query)
    return list(result.scalars().all())
