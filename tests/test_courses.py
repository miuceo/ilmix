import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_courses_crud_and_video_visibility(
    client: AsyncClient,
    admin_auth: dict,
    instructor_auth: dict,
    student_auth: dict,
):
    # Setup category
    cat_res = await client.post(
        "/api/v1/categories",
        json={"name": "Backend Engineering", "slug": "backend-engineering"},
        headers=admin_auth,
    )
    assert cat_res.status_code in (201, 400)
    cats = (await client.get("/api/v1/categories")).json()
    backend_cat = next(c for c in cats if c["slug"] == "backend-engineering")

    # 1. Student cannot create course
    student_course = await client.post(
        "/api/v1/courses",
        json={
            "title": "Student Course Attempt",
            "category_id": backend_cat["id"],
        },
        headers=student_auth,
    )
    assert student_course.status_code == 403

    # 2. Instructor creates course
    create_res = await client.post(
        "/api/v1/courses",
        json={
            "title": "Mastering FastAPI Async",
            "slug": "mastering-fastapi-async",
            "description": "Learn async web services in Python",
            "price": 29.99,
            "category_id": backend_cat["id"],
            "is_published": True,
        },
        headers=instructor_auth,
    )
    assert create_res.status_code == 201
    course_data = create_res.json()
    course_id = course_data["id"]
    slug = course_data["slug"]

    # 3. Add Lessons: 1 Preview and 1 Non-Preview
    preview_lesson_res = await client.post(
        f"/api/v1/courses/{course_id}/lessons",
        json={
            "title": "Intro Video (Preview)",
            "video_url": "https://video.host/intro.mp4",
            "order_index": 1,
            "duration_seconds": 300,
            "is_preview": True,
        },
        headers=instructor_auth,
    )
    assert preview_lesson_res.status_code == 201

    private_lesson_res = await client.post(
        f"/api/v1/courses/{course_id}/lessons",
        json={
            "title": "Secret Pro Video (Private)",
            "video_url": "https://video.host/private.mp4",
            "order_index": 2,
            "duration_seconds": 900,
            "is_preview": False,
        },
        headers=instructor_auth,
    )
    assert private_lesson_res.status_code == 201
    private_lesson_id = private_lesson_res.json()["id"]

    # 4. Public list courses test
    list_res = await client.get("/api/v1/courses?search=FastAPI&page=1&limit=10")
    assert list_res.status_code == 200
    paged = list_res.json()
    assert paged["total"] >= 1
    assert any(c["slug"] == slug for c in paged["items"])

    # 5. Public / Unauthenticated Course Detail
    # Preview lesson should show video_url; Private lesson MUST HIDE video_url
    detail_res = await client.get(f"/api/v1/courses/{slug}")
    assert detail_res.status_code == 200
    detail = detail_res.json()
    assert detail["is_enrolled"] is False
    assert len(detail["lessons"]) == 2

    preview_lesson = next(l for l in detail["lessons"] if l["is_preview"])
    private_lesson = next(l for l in detail["lessons"] if not l["is_preview"])
    assert preview_lesson["video_url"] == "https://video.host/intro.mp4"
    assert private_lesson["video_url"] is None

    # 6. Unenrolled Student cannot directly GET private lesson endpoint
    get_lesson_res = await client.get(f"/api/v1/lessons/{private_lesson_id}", headers=student_auth)
    assert get_lesson_res.status_code == 403

    # 7. Student enrolls in course
    enroll_res = await client.post(f"/api/v1/courses/{course_id}/enroll", headers=student_auth)
    assert enroll_res.status_code == 201

    # 8. Enrolled Student course detail now reveals private lesson video_url
    detail_enrolled = await client.get(f"/api/v1/courses/{slug}", headers=student_auth)
    assert detail_enrolled.status_code == 200
    det = detail_enrolled.json()
    assert det["is_enrolled"] is True
    priv = next(l for l in det["lessons"] if not l["is_preview"])
    assert priv["video_url"] == "https://video.host/private.mp4"

    # 9. Enrolled student can now GET private lesson directly
    get_lesson_res_enrolled = await client.get(f"/api/v1/lessons/{private_lesson_id}", headers=student_auth)
    assert get_lesson_res_enrolled.status_code == 200
    assert get_lesson_res_enrolled.json()["video_url"] == "https://video.host/private.mp4"
