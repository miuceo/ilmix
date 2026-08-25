import re
import uuid
from typing import Optional, Tuple, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, desc
from sqlalchemy.orm import selectinload
from app.models.course import Course
from app.models.category import Category
from app.models.lesson import Lesson
from app.schemas.course import CourseCreate, CourseUpdate
from app.crud.category import slugify


async def get_course_by_id(
    db: AsyncSession,
    course_id: int,
    load_relations: bool = True
) -> Optional[Course]:
    query = select(Course).where(Course.id == course_id)
    if load_relations:
        query = query.options(
            selectinload(Course.instructor),
            selectinload(Course.category),
            selectinload(Course.lessons),
        )
    result = await db.execute(query)
    return result.scalar_one_or_none()


async def get_course_by_slug(
    db: AsyncSession,
    slug: str,
    load_relations: bool = True
) -> Optional[Course]:
    query = select(Course).where(Course.slug == slug)
    if load_relations:
        query = query.options(
            selectinload(Course.instructor),
            selectinload(Course.category),
            selectinload(Course.lessons),
        )
    result = await db.execute(query)
    return result.scalar_one_or_none()


async def get_courses(
    db: AsyncSession,
    category_slug: Optional[str] = None,
    category_id: Optional[int] = None,
    search: Optional[str] = None,
    is_published: Optional[bool] = True,
    instructor_id: Optional[int] = None,
    page: int = 1,
    limit: int = 10,
) -> Tuple[List[Course], int]:
    query = select(Course)

    if is_published is not None:
        query = query.where(Course.is_published == is_published)

    if instructor_id is not None:
        query = query.where(Course.instructor_id == instructor_id)

    if category_id is not None:
        query = query.where(Course.category_id == category_id)
    elif category_slug:
        query = query.join(Course.category).where(Category.slug == category_slug)

    if search:
        search_filter = f"%{search.strip()}%"
        query = query.where(
            or_(
                Course.title.ilike(search_filter),
                Course.description.ilike(search_filter),
            )
        )

    # Count total matching
    count_query = select(func.count()).select_from(query.subquery())
    count_res = await db.execute(count_query)
    total = count_res.scalar_one() or 0

    # Pagination & options
    offset = (page - 1) * limit
    paginated_query = (
        query.options(
            selectinload(Course.instructor),
            selectinload(Course.category),
            selectinload(Course.lessons),
        )
        .order_by(desc(Course.created_at))
        .offset(offset)
        .limit(limit)
    )

    res = await db.execute(paginated_query)
    items = list(res.scalars().all())

    return items, total


async def create_course(
    db: AsyncSession,
    course_in: CourseCreate,
    instructor_id: int
) -> Course:
    base_slug = course_in.slug or slugify(course_in.title)
    slug = base_slug
    # Ensure unique slug
    existing = await get_course_by_slug(db, slug, load_relations=False)
    if existing:
        slug = f"{base_slug}-{uuid.uuid4().hex[:6]}"

    course = Course(
        title=course_in.title.strip(),
        slug=slug,
        description=course_in.description,
        price=course_in.price,
        thumbnail_url=course_in.thumbnail_url,
        category_id=course_in.category_id,
        instructor_id=instructor_id,
        is_published=course_in.is_published,
    )
    db.add(course)
    await db.commit()
    await db.refresh(course)
    return await get_course_by_id(db, course.id)


async def update_course(
    db: AsyncSession,
    course: Course,
    course_in: CourseUpdate
) -> Course:
    update_data = course_in.model_dump(exclude_unset=True)
    if "slug" in update_data and update_data["slug"]:
        new_slug = slugify(update_data["slug"])
        if new_slug != course.slug:
            existing = await get_course_by_slug(db, new_slug, load_relations=False)
            if existing and existing.id != course.id:
                new_slug = f"{new_slug}-{uuid.uuid4().hex[:6]}"
            update_data["slug"] = new_slug

    for field, value in update_data.items():
        setattr(course, field, value)

    await db.commit()
    await db.refresh(course)
    return await get_course_by_id(db, course.id)


async def delete_course(db: AsyncSession, course: Course) -> None:
    await db.delete(course)
    await db.commit()
