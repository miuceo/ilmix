import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_category_endpoints(
    client: AsyncClient,
    admin_auth: dict,
    student_auth: dict,
    instructor_auth: dict,
):
    # 1. Student cannot create category (403)
    res = await client.post(
        "/api/v1/categories",
        json={"name": "Machine Learning"},
        headers=student_auth,
    )
    assert res.status_code == 403

    # 2. Instructor cannot create category (403)
    res = await client.post(
        "/api/v1/categories",
        json={"name": "Machine Learning"},
        headers=instructor_auth,
    )
    assert res.status_code == 403

    # 3. Admin creates category
    res = await client.post(
        "/api/v1/categories",
        json={"name": "Machine Learning", "slug": "machine-learning"},
        headers=admin_auth,
    )
    assert res.status_code == 201
    cat_data = res.json()
    assert cat_data["name"] == "Machine Learning"
    assert cat_data["slug"] == "machine-learning"
    assert "id" in cat_data

    # 4. Public list categories
    list_res = await client.get("/api/v1/categories")
    assert list_res.status_code == 200
    categories = list_res.json()
    assert any(c["slug"] == "machine-learning" for c in categories)
