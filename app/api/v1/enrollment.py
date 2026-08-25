from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.schemas.enrollment import EnrollmentResponse
from app.schemas.course import CourseEnrolledResponse, InstructorSummary
from app.schemas.category import CategoryResponse
from app.crud import (
    course as crud_course,
    enrollment as crud_enrollment,
    progress as crud_progress,
)
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter(tags=["Enrollment"])


@router.post(
    "/courses/{id}/enroll",
    response_model=EnrollmentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def enroll_in_course(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Enroll the current user into a course (Instant free enrollment)."""
    course = await crud_course.get_course_by_id(db, id, load_relations=False)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )

    if not course.is_published and course.instructor_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot enroll in an unpublished course",
        )

    enrollment = await crud_enrollment.enroll_user(db, current_user.id, course.id)
    return enrollment


@router.get(
    "/users/me/courses",
    response_model=List[CourseEnrolledResponse],
)
async def get_my_enrolled_courses(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get list of courses the current user is enrolled in, along with progress %."""
    enrollments = await crud_enrollment.get_user_enrollments(db, current_user.id)

    results = []
    for enr in enrollments:
        course = enr.course
        total_lessons, completed_lessons, progress_percentage = (
            await crud_progress.get_course_progress(db, current_user.id, course.id)
        )

        results.append(
            CourseEnrolledResponse(
                id=course.id,
                title=course.title,
                slug=course.slug,
                description=course.description,
                thumbnail_url=course.thumbnail_url,
                instructor=InstructorSummary.model_validate(course.instructor)
                if course.instructor
                else None,
                category=CategoryResponse.model_validate(course.category)
                if course.category
                else None,
                enrolled_at=enr.enrolled_at,
                total_lessons=total_lessons,
                completed_lessons=completed_lessons,
                progress_percentage=progress_percentage,
            )
        )

    return results
