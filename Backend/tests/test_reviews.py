from tests.conftest import register_and_login


def _create_game(client, rawg_id=1, name="Hollow Knight"):
    r = client.post("/games/", json={"rawg_id": rawg_id, "name": name})
    assert r.status_code == 200, r.text
    return r.json()["id"]


def test_duplicate_review_is_rejected(client):
    headers = register_and_login(client)
    game_id = _create_game(client)

    r = client.post("/reviews/create", json={"game_id": game_id, "comment": "Great!", "user_rating": 5}, headers=headers)
    assert r.status_code == 200, r.text

    r = client.post("/reviews/create", json={"game_id": game_id, "comment": "again", "user_rating": 3}, headers=headers)
    assert r.status_code == 409


def test_update_review_by_non_owner_is_forbidden(client):
    alice_headers = register_and_login(client, username="alice", email="alice@example.com")
    bob_headers = register_and_login(client, username="bob", email="bob@example.com")
    game_id = _create_game(client)

    r = client.post("/reviews/create", json={"game_id": game_id, "comment": "Great!", "user_rating": 5}, headers=alice_headers)
    review_id = r.json()["id"]

    r = client.put(f"/reviews/{review_id}", json={"comment": "hijacked"}, headers=bob_headers)
    assert r.status_code == 403

    r = client.delete(f"/reviews/{review_id}", headers=bob_headers)
    assert r.status_code == 403


def test_update_review_with_falsy_comment_does_not_wipe_rating(client):
    headers = register_and_login(client)
    game_id = _create_game(client)

    r = client.post("/reviews/create", json={"game_id": game_id, "comment": "Great!", "user_rating": 5}, headers=headers)
    review_id = r.json()["id"]

    r = client.put(f"/reviews/{review_id}", json={"comment": ""}, headers=headers)
    assert r.status_code == 200, r.text
    assert r.json()["comment"] == ""
    assert r.json()["user_rating"] == 5


def test_empty_review_list_returns_200_not_404(client):
    r = client.get("/reviews/user/999999")
    assert r.status_code == 200
    assert r.json() == []
