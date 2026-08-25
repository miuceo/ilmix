import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_and_login_flow(client: AsyncClient):
    # 1. Register new student
    register_data = {
        "full_name": "Alice Wonderland",
        "email": "alice@example.com",
        "password": "SecretPassword123",
        "role": "student",
    }
    res = await client.post("/api/v1/auth/register", json=register_data)
    assert res.status_code == 201
    data = res.json()
    assert data["email"] == "alice@example.com"
    assert data["full_name"] == "Alice Wonderland"
    assert data["role"] == "student"
    assert "id" in data
    assert "hashed_password" not in data

    # 2. Duplicate registration should fail
    dup_res = await client.post("/api/v1/auth/register", json=register_data)
    assert dup_res.status_code == 400

    # 3. Login with wrong password
    bad_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "alice@example.com", "password": "WrongPassword"},
    )
    assert bad_login.status_code == 401

    # 4. Login with correct password
    login_res = await client.post(
        "/api/v1/auth/login",
        json={"email": "alice@example.com", "password": "SecretPassword123"},
    )
    assert login_res.status_code == 200
    token_data = login_res.json()
    assert "access_token" in token_data
    assert "refresh_token" in token_data
    assert token_data["token_type"] == "bearer"

    # 5. Access /auth/me with access token
    headers = {"Authorization": f"Bearer {token_data['access_token']}"}
    me_res = await client.get("/api/v1/auth/me", headers=headers)
    assert me_res.status_code == 200
    me_data = me_res.json()
    assert me_data["email"] == "alice@example.com"

    # 6. Refresh token flow
    refresh_res = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": token_data["refresh_token"]},
    )
    assert refresh_res.status_code == 200
    new_tokens = refresh_res.json()
    assert "access_token" in new_tokens
    assert "refresh_token" in new_tokens
