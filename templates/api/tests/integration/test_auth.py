"""Integration tests for auth endpoints (skeleton — extend as needed)."""
import pytest
from httpx import AsyncClient


@pytest.mark.skip(reason="Requires test database setup")
async def test_register_when_valid_then_returns_201(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/auth/register",
        json={"email": "test@example.com", "password": "supersecret123"},
    )
    assert response.status_code == 201
    data = response.json()
    assert "user" in data
    assert "tokens" in data
    assert data["user"]["email"] == "test@example.com"
    assert data["tokens"]["accessToken"]
    assert data["tokens"]["refreshToken"]


@pytest.mark.skip(reason="Requires test database setup")
async def test_login_when_invalid_password_then_returns_401(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "test@example.com", "password": "wrong"},
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_CREDENTIALS"
