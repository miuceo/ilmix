from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.schemas.lesson import LessonCreate, LessonUpdate, LessonResponse
from app.crud import (
    lesson as crud_lesson,
    course as crud_course,
    enrollment as crud_enrollment,
)
from app.core.dependencies import get_current_user, require_roles
from app.models.user import User, UserRole

router = APIRouter(tags=["Lessons"])


@router.post(
    "/courses/{course_id}/lessons",
    response_model=LessonResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_lesson(
    course_id: int,
    lesson_in: LessonCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles([UserRole.INSTRUCTOR, UserRole.ADMIN])),
):
    """Add a lesson to a course (Course owner instructor or Admin only)."""
    course = await crud_course.get_course_by_id(db, course_id, load_relations=False)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )

    if course.instructor_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to add lessons to this course",
        )

    return await crud_lesson.create_lesson(db, course_id, lesson_in)


@router.put("/lessons/{id}", response_model=LessonResponse)
async def update_lesson(
    id: int,
    lesson_in: LessonUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles([UserRole.INSTRUCTOR, UserRole.ADMIN])),
):
    """Update a lesson (Course owner instructor or Admin only)."""
    lesson = await crud_lesson.get_lesson_by_id(db, id, load_course=True)
    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found",
        )

    if lesson.course.instructor_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to modify this lesson",
        )

    return await crud_lesson.update_lesson(db, lesson, lesson_in)


@router.delete("/lessons/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_lesson(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles([UserRole.INSTRUCTOR, UserRole.ADMIN])),
):
    """Delete a lesson (Course owner instructor or Admin only)."""
    lesson = await crud_lesson.get_lesson_by_id(db, id, load_course=True)
    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found",
        )

    if lesson.course.instructor_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete this lesson",
        )

    await crud_lesson.delete_lesson(db, lesson)
    return None


@router.get("/lessons/{id}", response_model=LessonResponse)
async def get_lesson(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get full lesson details including video_url.
    Protected: Accessible only if user is enrolled OR lesson is a preview OR user owns the course or is admin.
    """
    lesson = await crud_lesson.get_lesson_by_id(db, id, load_course=True)
    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found",
        )

    # Check permission
    is_owner = lesson.course.instructor_id == current_user.id
    is_admin = current_user.role == UserRole.ADMIN
    is_preview = lesson.is_preview
    is_enrolled = await crud_enrollment.is_user_enrolled(db, current_user.id, lesson.course_id)

    if not (is_owner or is_admin or is_preview or is_enrolled):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You must enroll in this course to access this lesson.",
        )

    return lesson
