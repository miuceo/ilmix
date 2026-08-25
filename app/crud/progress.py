from datetime import datetime, timezone
from typing import Set, Tuple, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
from app.models.progress import LessonProgress
from app.models.lesson import Lesson


async def get_lesson_progress(
    db: AsyncSession,
    user_id: int,
    lesson_id: int
) -> Optional[LessonProgress]:
    query = select(LessonProgress).where(
        and_(
            LessonProgress.user_id == user_id,
            LessonProgress.lesson_id == lesson_id,
        )
    )
    result = await db.execute(query)
    return result.scalar_one_or_none()


async def mark_lesson_completed(
    db: AsyncSession,
    user_id: int,
    lesson_id: int,
    completed: bool = True
) -> LessonProgress:
    progress = await get_lesson_progress(db, user_id, lesson_id)
    now = datetime.now(timezone.utc)
    if progress:
        progress.completed = completed
        progress.completed_at = now if completed else None
    else:
        progress = LessonProgress(
            user_id=user_id,
            lesson_id=lesson_id,
            completed=completed,
            completed_at=now if completed else None,
        )
        db.add(progress)

    await db.commit()
    await db.refresh(progress)
    return progress


async def get_completed_lesson_ids_for_course(
    db: AsyncSession,
    user_id: int,
    course_id: int
) -> Set[int]:
    query = (
        select(LessonProgress.lesson_id)
        .join(Lesson, LessonProgress.lesson_id == Lesson.id)
        .where(
            and_(
                LessonProgress.user_id == user_id,
                Lesson.course_id == course_id,
                LessonProgress.completed.is_(True),
            )
        )
    )
    result = await db.execute(query)
    return set(result.scalars().all())


async def get_course_progress(
    db: AsyncSession,
    user_id: int,
    course_id: int
) -> Tuple[int, int, float]:
    # Count total lessons in course
    total_query = select(func.count(Lesson.id)).where(Lesson.course_id == course_id)
    total_res = await db.execute(total_query)
    total_lessons = total_res.scalar_one() or 0

    if total_lessons == 0:
        return 0, 0, 0.0

    # Count completed lessons
    completed_ids = await get_completed_lesson_ids_for_course(db, user_id, course_id)
    completed_lessons = len(completed_ids)
    completion_percentage = round((completed_lessons / total_lessons) * 100, 1)

    return total_lessons, completed_lessons, completion_percentage
