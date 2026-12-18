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


async def test_login_with_wrong_password_returns_401(client, user_data, created_user):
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


async def test_get_me_as_other_user_returns_other_user(
    client, other_auth_headers, other_user_data
):
    response = await client.get("/users/me", headers=other_auth_headers)
    assert response.status_code == 200
    assert response.json()["email"] == other_user_data["email"]


async def test_get_me_as_admin_returns_is_admin_true(client, admin_headers):
    response = await client.get("/users/me", headers=admin_headers)
    assert response.status_code == 200
    assert response.json()["is_admin"] is True
