async def test_create_user_return_201(client, user_data):
    response = await client.post("/users/", json=user_data)
    data = response.json()
    assert response.status_code == 201
    assert data["username"] == user_data["username"]
    assert data["email"] == user_data["email"]
    assert "password" not in data
    assert "password_hash" not in data


async def test_create_user_duplicate_username_returns_409(client, user_data):
    await client.post("/users/", json=user_data)
    response = await client.post(
        "/users/", json={**user_data, "email": "other-test-email@example.com"}
    )
    assert response.status_code == 409
    assert response.json()["detail"] == "A User with this username already exists"


async def test_create_user_duplicate_email_returns_409(client, user_data):
    await client.post("/users/", json=user_data)
    response = await client.post("/users/", json={**user_data, "username": "testuser2"})
    assert response.status_code == 409
    assert response.json()["detail"] == "Email already registered"
