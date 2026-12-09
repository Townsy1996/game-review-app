async def test_create_user_return_201(client):
    user_data = {
        "username": "testuser1",
        "email": "test-email@example.com",
        "password": "Testpassword@123",
    }
    response = await client.post("/users/", json=user_data)
    data = response.json()
    assert response.status_code == 201
    assert data["username"] == user_data["username"]
    assert data["email"] == user_data["email"]
    assert "password" not in data
    assert "password_hash" not in data
