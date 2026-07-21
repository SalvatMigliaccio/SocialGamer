from tests.conftest import register_and_login


def test_genre_filter_returns_only_matching_games(client):
    client.post("/games/", json={"rawg_id": 1, "name": "Hollow Knight", "genre": "Metroidvania"})
    client.post("/games/", json={"rawg_id": 2, "name": "FIFA 24", "genre": "Sports"})

    r = client.get("/games/", params={"genre": "Metroidvania"})
    assert r.status_code == 200
    names = [game["name"] for game in r.json()]
    assert names == ["Hollow Knight"]


def test_average_rating_is_computed_from_reviews(client):
    headers_a = register_and_login(client, username="alice", email="alice@example.com")
    headers_b = register_and_login(client, username="bob", email="bob@example.com")

    r = client.post("/games/", json={"rawg_id": 1, "name": "Hollow Knight"})
    game_id = r.json()["id"]

    client.post("/reviews/create", json={"game_id": game_id, "comment": "great", "user_rating": 5}, headers=headers_a)
    client.post("/reviews/create", json={"game_id": game_id, "comment": "good", "user_rating": 3}, headers=headers_b)

    r = client.get(f"/games/{game_id}")
    assert r.status_code == 200
    assert r.json()["review_count"] == 2
    assert r.json()["average_rating"] == 4.0
