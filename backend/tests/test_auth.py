async def test_get_me_with_valid_token_returns_200(client, auth_headers, user_data):
    response = await client.get("/users/me", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["email"] == user_data["email"]


async def test_get_me_without_token_returns_401(client):
    response = await client.get("/users/me")
    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"


async def test_get_me_with_junk_token_returns_401(client):
    response = await client.get(
        "/users/me", headers={"Authorization": "Bearer notarealtoken"}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"


async def test_login_with_wrong_password_returns_401(client, user_data):
    await client.post("/users/", json=user_data)
    response = await client.post(
        "/users/token",
        data={"username": user_data["email"], "password": "INCORRECT_PASSWORD"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect Email or password"


async def test_login_with_unknown_email_returns_401(client):
    response = await client.post(
        "/users/token",
        data={"username": "MADEUPEMAIL@example.com", "password": "Madeuppassword1@"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect Email or password"
