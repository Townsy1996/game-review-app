async def test_get_games_returns_list(client):
    response = await client.get("/games/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
