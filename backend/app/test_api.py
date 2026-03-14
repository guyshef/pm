import pytest
from fastapi.testclient import TestClient

from app.db import get_db_path, init_db
from app.main import app


@pytest.fixture
def client(tmp_path):
    db_path = str(tmp_path / "test.db")
    init_db(db_path)
    app.dependency_overrides[get_db_path] = lambda: db_path
    yield TestClient(app, raise_server_exceptions=True)
    app.dependency_overrides.clear()


# --- Board ---

def test_get_board(client):
    r = client.get("/api/board")
    assert r.status_code == 200
    data = r.json()
    assert len(data["columns"]) == 5
    assert len(data["cards"]) == 8


def test_get_board_column_order(client):
    r = client.get("/api/board")
    col_ids = [c["id"] for c in r.json()["columns"]]
    assert col_ids == ["col-backlog", "col-discovery", "col-progress", "col-review", "col-done"]


# --- Columns ---

def test_update_column_title(client):
    r = client.patch("/api/columns/col-backlog", json={"title": "Ice Box"})
    assert r.status_code == 200
    assert r.json()["title"] == "Ice Box"


def test_update_column_not_found(client):
    r = client.patch("/api/columns/col-nope", json={"title": "X"})
    assert r.status_code == 404


# --- Cards ---

def test_create_card(client):
    r = client.post("/api/cards", json={
        "id": "card-99",
        "column_id": "col-backlog",
        "title": "New Card",
        "details": "Details here.",
    })
    assert r.status_code == 201
    assert r.json()["id"] == "card-99"


def test_create_card_appears_in_board(client):
    client.post("/api/cards", json={
        "id": "card-99",
        "column_id": "col-backlog",
        "title": "New Card",
        "details": "",
    })
    board = client.get("/api/board").json()
    assert "card-99" in board["cards"]
    backlog = next(c for c in board["columns"] if c["id"] == "col-backlog")
    assert "card-99" in backlog["cardIds"]


def test_update_card(client):
    r = client.patch("/api/cards/card-1", json={"title": "Updated", "details": "New details."})
    assert r.status_code == 200
    assert r.json()["title"] == "Updated"


def test_update_card_not_found(client):
    r = client.patch("/api/cards/card-999", json={"title": "X", "details": ""})
    assert r.status_code == 404


def test_delete_card(client):
    r = client.delete("/api/cards/card-1")
    assert r.status_code == 204
    board = client.get("/api/board").json()
    assert "card-1" not in board["cards"]


def test_delete_card_not_found(client):
    r = client.delete("/api/cards/card-999")
    assert r.status_code == 404


def test_move_card(client):
    r = client.patch("/api/cards/card-1/move", json={"column_id": "col-done", "position": 0})
    assert r.status_code == 200
    board = r.json()
    done = next(c for c in board["columns"] if c["id"] == "col-done")
    backlog = next(c for c in board["columns"] if c["id"] == "col-backlog")
    assert "card-1" in done["cardIds"]
    assert "card-1" not in backlog["cardIds"]


def test_move_card_not_found(client):
    r = client.patch("/api/cards/card-999/move", json={"column_id": "col-done", "position": 0})
    assert r.status_code == 404
