import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_enrollment_progress_and_reviews_workflow(
    client: AsyncClient,
    admin_auth: dict,
    instructor_auth: dict,
    student_auth: dict,
):
    # Setup category and course
    cat_res = await client.post(
        "/api/v1/categories",
        json={"name": "Full Stack Category", "slug": "full-stack-cat"},
        headers=admin_auth,
    )
    cat_id = cat_res.json()["id"]

    course_res = await client.post(
        "/api/v1/courses",
        json={
            "title": "Full Stack Mastery Course",
            "slug": "full-stack-mastery",
            "category_id": cat_id,
            "is_published": True,
        },
        headers=instructor_auth,
    )
    course_id = course_res.json()["id"]

    # Add 2 lessons
    l1_res = await client.post(
        f"/api/v1/courses/{course_id}/lessons",
        json={"title": "Part 1", "video_url": "https://video.host/1", "order_index": 1},
        headers=instructor_auth,
    )
    l1_id = l1_res.json()["id"]

    l2_res = await client.post(
        f"/api/v1/courses/{course_id}/lessons",
        json={"title": "Part 2", "video_url": "https://video.host/2", "order_index": 2},
        headers=instructor_auth,
    )
    l2_id = l2_res.json()["id"]

    # Student enrolls
    enr_res = await client.post(f"/api/v1/courses/{course_id}/enroll", headers=student_auth)
    assert enr_res.status_code == 201

    # Check initial progress (0%)
    prog0 = await client.get(f"/api/v1/courses/{course_id}/progress", headers=student_auth)
    assert prog0.status_code == 200
    assert prog0.json()["completion_percentage"] == 0.0
    assert prog0.json()["completed_lessons"] == 0
    assert prog0.json()["total_lessons"] == 2

    # Complete lesson 1
    comp1 = await client.post(f"/api/v1/lessons/{l1_id}/complete", headers=student_auth)
    assert comp1.status_code == 200
    assert comp1.json()["completed"] is True

    # Progress should now be 50%
    prog1 = await client.get(f"/api/v1/courses/{course_id}/progress", headers=student_auth)
    assert prog1.status_code == 200
    assert prog1.json()["completion_percentage"] == 50.0
    assert prog1.json()["completed_lessons"] == 1

    # Complete lesson 2
    comp2 = await client.post(f"/api/v1/lessons/{l2_id}/complete", headers=student_auth)
    assert comp2.status_code == 200

    # Progress should now be 100%
    prog2 = await client.get(f"/api/v1/courses/{course_id}/progress", headers=student_auth)
    assert prog2.status_code == 200
    assert prog2.json()["completion_percentage"] == 100.0
    assert prog2.json()["completed_lessons"] == 2

    # Verify /users/me/courses includes this course with 100% progress
    my_courses_res = await client.get("/api/v1/users/me/courses", headers=student_auth)
    assert my_courses_res.status_code == 200
    my_courses = my_courses_res.json()
    enrolled_course = next(c for c in my_courses if c["id"] == course_id)
    assert enrolled_course["progress_percentage"] == 100.0
    assert enrolled_course["completed_lessons"] == 2

    # Add review
    review_res = await client.post(
        f"/api/v1/courses/{course_id}/reviews",
        json={"rating": 5, "comment": "Outstanding course!"},
        headers=student_auth,
    )
    assert review_res.status_code == 201
    assert review_res.json()["rating"] == 5

    # Get reviews
    reviews_res = await client.get(f"/api/v1/courses/{course_id}/reviews")
    assert reviews_res.status_code == 200
    assert len(reviews_res.json()) >= 1
