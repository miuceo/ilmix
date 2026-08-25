from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.schemas.course import (
    CourseCreate,
    CourseUpdate,
    CourseResponse,
    CourseDetailResponse,
    PaginatedCoursesResponse,
)
from app.schemas.lesson import LessonItemResponse
from app.crud import (
    course as crud_course,
    category as crud_category,
    enrollment as crud_enrollment,
    progress as crud_progress,
)
from app.core.dependencies import (
    get_current_user,
    get_current_user_optional,
    require_roles,
)
from app.models.user import User, UserRole

router = APIRouter(prefix="/courses", tags=["Courses"])


@router.get("", response_model=PaginatedCoursesResponse)
async def list_courses(
    category: Optional[str] = Query(None, description="Category slug or ID"),
    search: Optional[str] = Query(None, description="Search query in title or description"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db),
):
    """List published courses with optional filtering and pagination."""
    category_id = None
    category_slug = None
    if category:
        if category.isdigit():
            category_id = int(category)
        else:
            category_slug = category

    items, total = await crud_course.get_courses(
        db,
        category_slug=category_slug,
        category_id=category_id,
        search=search,
        is_published=True,
        page=page,
        limit=limit,
    )
    pages = (total + limit - 1) // limit if total > 0 else 1

    # Populate total_lessons for each course item
    course_responses = []
    for c in items:
        resp = CourseResponse.model_validate(c)
        resp.total_lessons = len(c.lessons) if c.lessons else 0
        course_responses.append(resp)

    return {
        "items": course_responses,
        "total": total,
        "page": page,
        "limit": limit,
        "pages": pages,
    }


@router.get("/{slug}", response_model=CourseDetailResponse)
async def get_course_by_slug(
    slug: str,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    """
    Get course details with lessons.
    - Preview lessons show video_url to everyone.
    - Non-preview lessons hide video_url unless requester is enrolled or is course owner.
    """
    course = await crud_course.get_course_by_slug(db, slug)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )

    # Check permission if course is unpublished
    is_owner = current_user and current_user.id == course.instructor_id
    is_admin = current_user and current_user.role == UserRole.ADMIN
    if not course.is_published and not (is_owner or is_admin):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )

    # Check enrollment
    is_enrolled = False
    completed_lesson_ids = set()
    progress_percentage = 0.0

    if current_user:
        if is_owner or is_admin:
            is_enrolled = True
        else:
            is_enrolled = await crud_enrollment.is_user_enrolled(db, current_user.id, course.id)

        if is_enrolled:
            completed_lesson_ids = await crud_progress.get_completed_lesson_ids_for_course(
                db, current_user.id, course.id
            )
            _, _, progress_percentage = await crud_progress.get_course_progress(
                db, current_user.id, course.id
            )

    can_view_all_videos = is_owner or is_admin or is_enrolled

    # Build lessons with masked video_url if not authorized
    lesson_items = []
    for lesson in course.lessons:
        has_access_to_video = can_view_all_videos or lesson.is_preview
        lesson_items.append(
            LessonItemResponse(
                id=lesson.id,
                course_id=lesson.course_id,
                title=lesson.title,
                video_url=lesson.video_url if has_access_to_video else None,
                order_index=lesson.order_index,
                duration_seconds=lesson.duration_seconds,
                is_preview=lesson.is_preview,
                is_completed=lesson.id in completed_lesson_ids if current_user else None,
            )
        )

    resp_dict = CourseResponse.model_validate(course).model_dump()
    resp_dict["lessons"] = lesson_items
    resp_dict["is_enrolled"] = is_enrolled
    resp_dict["progress_percentage"] = progress_percentage if is_enrolled else None
    resp_dict["total_lessons"] = len(course.lessons)

    return resp_dict


@router.post("", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
async def create_course(
    course_in: CourseCreate,
    db: AsyncSession = Depends(get_db),
    current_instructor: User = Depends(require_roles([UserRole.INSTRUCTOR, UserRole.ADMIN])),
):
    """Create a new course (Instructor or Admin only)."""
    # Verify category exists
    category = await crud_category.get_category_by_id(db, course_in.category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category not found",
        )

    created = await crud_course.create_course(db, course_in, current_instructor.id)
    resp = CourseResponse.model_validate(created)
    resp.total_lessons = 0
    return resp


@router.put("/{id}", response_model=CourseResponse)
async def update_course(
    id: int,
    course_in: CourseUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles([UserRole.INSTRUCTOR, UserRole.ADMIN])),
):
    """Update a course (Owner instructor or Admin only)."""
    course = await crud_course.get_course_by_id(db, id)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )

    # Must be owner or admin
    if course.instructor_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to modify this course",
        )

    if course_in.category_id is not None:
        category = await crud_category.get_category_by_id(db, course_in.category_id)
        if not category:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Category not found",
            )

    updated = await crud_course.update_course(db, course, course_in)
    resp = CourseResponse.model_validate(updated)
    resp.total_lessons = len(updated.lessons) if updated.lessons else 0
    return resp


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_course(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles([UserRole.INSTRUCTOR, UserRole.ADMIN])),
):
    """Delete a course (Owner instructor or Admin only)."""
    course = await crud_course.get_course_by_id(db, id, load_relations=False)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )

    if course.instructor_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete this course",
        )

    await crud_course.delete_course(db, course)
    return None
