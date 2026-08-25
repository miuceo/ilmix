from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.schemas.progress import (
    LessonProgressResponse,
    CourseProgressResponse,
)
from app.crud import (
    lesson as crud_lesson,
    course as crud_course,
    progress as crud_progress,
    enrollment as crud_enrollment,
)
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter(tags=["Progress"])


@router.post("/lessons/{id}/complete", response_model=LessonProgressResponse)
async def mark_lesson_completed(
    id: int,
    completed: bool = True,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Mark a lesson as completed (or incomplete) for the current user."""
    lesson = await crud_lesson.get_lesson_by_id(db, id, load_course=True)
    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found",
        )

    # Check if user is enrolled or course owner
    is_owner = lesson.course.instructor_id == current_user.id
    is_enrolled = await crud_enrollment.is_user_enrolled(db, current_user.id, lesson.course_id)
    if not is_enrolled and not is_owner:
        # Auto enroll if not yet enrolled
        await crud_enrollment.enroll_user(db, current_user.id, lesson.course_id)

    progress = await crud_progress.mark_lesson_completed(
        db, user_id=current_user.id, lesson_id=id, completed=completed
    )
    return progress


@router.get("/courses/{id}/progress", response_model=CourseProgressResponse)
async def get_course_completion_progress(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get the current user's overall completion percentage for a course."""
    course = await crud_course.get_course_by_id(db, id, load_relations=False)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )

    total_lessons, completed_lessons, completion_percentage = (
        await crud_progress.get_course_progress(db, current_user.id, id)
    )

    return {
        "course_id": id,
        "total_lessons": total_lessons,
        "completed_lessons": completed_lessons,
        "completion_percentage": completion_percentage,
    }
