import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_lesson_permissions_and_crud(
    client: AsyncClient,
    admin_auth: dict,
    instructor_auth: dict,
    student_auth: dict,
):
    # Setup category and course
    cat_res = await client.post(
        "/api/v1/categories",
        json={"name": "Lesson Mgmt Category", "slug": "lesson-mgmt-cat"},
        headers=admin_auth,
    )
    cat_id = cat_res.json()["id"]

    course_res = await client.post(
        "/api/v1/courses",
        json={
            "title": "Lesson Management Test Course",
            "slug": "lesson-mgmt-test",
            "category_id": cat_id,
            "is_published": True,
        },
        headers=instructor_auth,
    )
    course_id = course_res.json()["id"]

    # Student cannot add lesson
    bad_add = await client.post(
        f"/api/v1/courses/{course_id}/lessons",
        json={"title": "Unauthorized Lesson", "video_url": "https://video.com/1"},
        headers=student_auth,
    )
    assert bad_add.status_code == 403

    # Instructor adds lesson
    add_res = await client.post(
        f"/api/v1/courses/{course_id}/lessons",
        json={
            "title": "Lesson 1 Basics",
            "video_url": "https://video.com/1",
            "order_index": 1,
            "duration_seconds": 120,
            "is_preview": True,
        },
        headers=instructor_auth,
    )
    assert add_res.status_code == 201
    lesson_id = add_res.json()["id"]

    # Instructor updates lesson
    update_res = await client.put(
        f"/api/v1/lessons/{lesson_id}",
        json={"title": "Lesson 1 - Updated Title"},
        headers=instructor_auth,
    )
    assert update_res.status_code == 200
    assert update_res.json()["title"] == "Lesson 1 - Updated Title"

    # Preview lesson accessible by student
    preview_access = await client.get(f"/api/v1/lessons/{lesson_id}", headers=student_auth)
    assert preview_access.status_code == 200

    # Instructor deletes lesson
    del_res = await client.delete(f"/api/v1/lessons/{lesson_id}", headers=instructor_auth)
    assert del_res.status_code == 204
