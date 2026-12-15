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
