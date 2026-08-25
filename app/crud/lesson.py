from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from app.models.lesson import Lesson
from app.schemas.lesson import LessonCreate, LessonUpdate


async def get_lesson_by_id(
    db: AsyncSession,
    lesson_id: int,
    load_course: bool = True
) -> Optional[Lesson]:
    query = select(Lesson).where(Lesson.id == lesson_id)
    if load_course:
        query = query.options(selectinload(Lesson.course))
    result = await db.execute(query)
    return result.scalar_one_or_none()


async def get_lessons_by_course(
    db: AsyncSession,
    course_id: int
) -> List[Lesson]:
    query = (
        select(Lesson)
        .where(Lesson.course_id == course_id)
        .order_by(Lesson.order_index, Lesson.id)
    )
    result = await db.execute(query)
    return list(result.scalars().all())


async def create_lesson(
    db: AsyncSession,
    course_id: int,
    lesson_in: LessonCreate
) -> Lesson:
    # If order_index is default 1 or not provided, calculate next index
    if lesson_in.order_index == 1:
        max_order_query = select(func.max(Lesson.order_index)).where(Lesson.course_id == course_id)
        res = await db.execute(max_order_query)
        max_order = res.scalar_one_or_none()
        order_index = (max_order or 0) + 1
    else:
        order_index = lesson_in.order_index

    lesson = Lesson(
        course_id=course_id,
        title=lesson_in.title.strip(),
        video_url=lesson_in.video_url.strip(),
        order_index=order_index,
        duration_seconds=lesson_in.duration_seconds,
        is_preview=lesson_in.is_preview,
    )
    db.add(lesson)
    await db.commit()
    await db.refresh(lesson)
    return lesson


async def update_lesson(
    db: AsyncSession,
    lesson: Lesson,
    lesson_in: LessonUpdate
) -> Lesson:
    update_data = lesson_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if value is not None and isinstance(value, str):
            value = value.strip()
        setattr(lesson, field, value)

    await db.commit()
    await db.refresh(lesson)
    return lesson


async def delete_lesson(db: AsyncSession, lesson: Lesson) -> None:
    await db.delete(lesson)
    await db.commit()
