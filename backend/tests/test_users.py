from tests.constants import VALID_USER
import pytest


async def test_create_user_return_201(client, user_data):
    response = await client.post("/users/", json=user_data)
    data = response.json()
    assert response.status_code == 201
    assert data["username"] == user_data["username"]
    assert data["email"] == user_data["email"]
    assert "password" not in data
    assert "password_hash" not in data


async def test_create_user_duplicate_username_returns_409(client, user_data):
    first_response = await client.post("/users/", json=user_data)
    assert first_response.status_code == 201
    response = await client.post(
        "/users/", json={**user_data, "email": "other-test-email@example.com"}
    )
    assert response.status_code == 409
    assert response.json()["detail"] == "A User with this username already exists"


async def test_create_user_duplicate_email_returns_409(client, user_data):
    first_response = await client.post("/users/", json=user_data)
    assert first_response.status_code == 201
    response = await client.post("/users/", json={**user_data, "username": "testuser2"})
    assert response.status_code == 409
    assert response.json()["detail"] == "Email already registered"


@pytest.mark.parametrize(
    "bad_data, expected_field",
    [
        ({**VALID_USER, "password": "alllower1@"}, "password"),
        ({**VALID_USER, "password": "Nonumber@"}, "password"),
        ({**VALID_USER, "password": "Nospecialchar1"}, "password"),
        ({**VALID_USER, "password": "Short1@"}, "password"),
        ({**VALID_USER, "username": "ab"}, "username"),
        ({**VALID_USER, "email": "notAnEmail"}, "email"),
    ],
    ids=[
        "no_uppercase",
        "no_number",
        "no_special_char",
        "password_too_short",
        "username_too_short",
        "invalid_email",
    ],
)
async def test_create_user_invalid_input_returns_422(client, bad_data, expected_field):
    response = await client.post("/users/", json=bad_data)
    assert response.status_code == 422
    assert expected_field in response.json()["detail"][0]["loc"]


async def test_get_user_does_not_expose_private_fields(client, user_data):
    response = await client.post("/users/", json=user_data)
    user_id = response.json()["id"]
    check_response = await client.get(f"/users/{user_id}")
    data = check_response.json()
    assert check_response.status_code == 200
    assert "email" not in data
    assert "password_hash" not in data
    assert "is_admin" not in data
