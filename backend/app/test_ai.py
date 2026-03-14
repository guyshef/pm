import json
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from app.ai import _apply_actions, chat
from app.db import get_db_path, init_db
from app.main import app


@pytest.fixture
def db(tmp_path):
    path = str(tmp_path / "test.db")
    init_db(path)
    return path


@pytest.fixture
def client(tmp_path):
    db_path = str(tmp_path / "test.db")
    init_db(db_path)
    app.dependency_overrides[get_db_path] = lambda: db_path
    yield TestClient(app, raise_server_exceptions=True)
    app.dependency_overrides.clear()


# --- Mock mode (no API key) ---

def test_mock_chat_returns_reply_and_board(db):
    result = chat("hello", [], db)
    assert "reply" in result
    assert "board" in result
    assert "mock mode" in result["reply"].lower()
    assert len(result["board"]["columns"]) == 5


def test_mock_chat_board_unchanged(db):
    result = chat("do something", [], db)
    assert len(result["board"]["cards"]) == 8


# --- _apply_actions ---

def test_apply_move_card(db):
    _apply_actions([{"type": "move_card", "card_id": "card-1", "to_column_id": "col-done", "position": 0}], db)
    from app.db import get_board
    board = get_board(1, db)
    done = next(c for c in board["columns"] if c["id"] == "col-done")
    assert "card-1" in done["cardIds"]


def test_apply_create_card(db):
    _apply_actions([{"type": "create_card", "column_id": "col-backlog", "title": "AI task", "details": ""}], db)
    from app.db import get_board
    board = get_board(1, db)
    titles = [board["cards"][cid]["title"] for cid in board["cards"]]
    assert "AI task" in titles


def test_apply_delete_card(db):
    _apply_actions([{"type": "delete_card", "card_id": "card-1"}], db)
    from app.db import get_board
    board = get_board(1, db)
    assert "card-1" not in board["cards"]


def test_apply_rename_column(db):
    _apply_actions([{"type": "rename_column", "column_id": "col-backlog", "title": "Ice Box"}], db)
    from app.db import get_board
    board = get_board(1, db)
    col = next(c for c in board["columns"] if c["id"] == "col-backlog")
    assert col["title"] == "Ice Box"


def test_apply_invalid_action_skipped(db):
    # Should not raise
    _apply_actions([{"type": "unknown_action", "card_id": "x"}], db)


# --- /api/chat endpoint ---

def test_chat_endpoint_mock_mode(client):
    r = client.post("/api/chat", json={"message": "hello", "history": []})
    assert r.status_code == 200
    data = r.json()
    assert "reply" in data
    assert "board" in data


def test_chat_endpoint_with_anthropic(client):
    mock_response = MagicMock()
    mock_response.content = [MagicMock(text=json.dumps({
        "reply": "Done! I moved card-1 to Done.",
        "actions": [{"type": "move_card", "card_id": "card-1", "to_column_id": "col-done", "position": 0}],
    }))]

    with patch.dict("os.environ", {"ANTHROPIC_API_KEY": "test-key"}):
        with patch("anthropic.Anthropic") as mock_cls:
            mock_cls.return_value.messages.create.return_value = mock_response
            r = client.post("/api/chat", json={"message": "Move card-1 to Done", "history": []})

    assert r.status_code == 200
    data = r.json()
    assert data["reply"] == "Done! I moved card-1 to Done."
    done = next(c for c in data["board"]["columns"] if c["id"] == "col-done")
    assert "card-1" in done["cardIds"]
