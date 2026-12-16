"""Integration tests using a real SQLite database via Flask test client.

Upstream had no tests. These exercise the full HTTP -> resource -> DB path.
"""
import pytest

from app import create_app
from app.db import db as _db


@pytest.fixture()
def client(tmp_path):
    app = create_app(f"sqlite:///{tmp_path / 'test.db'}")
    with app.test_client() as c:
        yield c
    with app.app_context():
        _db.session.remove()
        _db.engine.dispose()


def test_empty_list(client):
    r = client.get("/todos")
    assert r.status_code == 200
    assert r.get_json() == []


def test_create_and_read(client):
    r = client.post("/todos", json={"task": "buy milk"})
    assert r.status_code == 201
    assert r.get_json()["task"] == "buy milk"
    todo_id = r.get_json()["id"]

    r = client.get(f"/todos/{todo_id}")
    assert r.status_code == 200
    assert r.get_json()["task"] == "buy milk"


def test_create_rejects_bad_input(client):
    assert client.post("/todos", json={}).status_code == 422
    assert client.post("/todos", json={"task": ""}).status_code == 422
    assert client.post("/todos", json={"task": 123}).status_code == 422


def test_update(client):
    todo_id = client.post("/todos", json={"task": "old"}).get_json()["id"]
    r = client.put(f"/todos/{todo_id}", json={"task": "new"})
    assert r.status_code == 200
    assert client.get(f"/todos/{todo_id}").get_json()["task"] == "new"


def test_update_missing_returns_404(client):
    # Upstream crashed here (AttributeError on None). Fork returns 404.
    r = client.put("/todos/999", json={"task": "x"})
    assert r.status_code == 404


def test_delete(client):
    todo_id = client.post("/todos", json={"task": "delete me"}).get_json()["id"]
    assert client.delete(f"/todos/{todo_id}").status_code == 204
    assert client.get(f"/todos/{todo_id}").status_code == 404


def test_pagination_and_count(client):
    for i in range(10):
        client.post("/todos", json={"task": f"task {i}"})
    assert client.get("/todos/meta/count").get_json()["count"] == 10

    page1 = client.get("/todos?limit=3&offset=0").get_json()
    page2 = client.get("/todos?limit=3&offset=3").get_json()
    assert len(page1) == 3 and len(page2) == 3
    ids1 = {x["id"] for x in page1}
    ids2 = {x["id"] for x in page2}
    assert ids1.isdisjoint(ids2)


def test_pagination_rejects_bad_params(client):
    assert client.get("/todos?limit=0").status_code == 422
    assert client.get("/todos?offset=-1").status_code == 422
    assert client.get("/todos?limit=abc").status_code == 422
