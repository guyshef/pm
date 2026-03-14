import pytest
from app.db import (
    create_card,
    delete_card,
    get_board,
    init_db,
    move_card,
    update_card,
    update_column_title,
)

DB = ":memory:"


@pytest.fixture
def db(tmp_path):
    path = str(tmp_path / "test.db")
    init_db(path)
    return path


def test_init_creates_schema_and_seeds(db):
    board = get_board(1, db)
    assert len(board["columns"]) == 5
    assert len(board["cards"]) == 8


def test_init_is_idempotent(db):
    init_db(db)  # second call should not raise or duplicate data
    board = get_board(1, db)
    assert len(board["columns"]) == 5


def test_get_board_structure(db):
    board = get_board(1, db)
    col_ids = [c["id"] for c in board["columns"]]
    assert col_ids == ["col-backlog", "col-discovery", "col-progress", "col-review", "col-done"]
    assert "card-1" in board["cards"]
    assert board["cards"]["card-1"]["title"] == "Align roadmap themes"


def test_get_board_column_card_order(db):
    board = get_board(1, db)
    backlog = next(c for c in board["columns"] if c["id"] == "col-backlog")
    assert backlog["cardIds"] == ["card-1", "card-2"]


def test_update_column_title(db):
    result = update_column_title("col-backlog", "New Title", db)
    assert result["title"] == "New Title"
    board = get_board(1, db)
    col = next(c for c in board["columns"] if c["id"] == "col-backlog")
    assert col["title"] == "New Title"


def test_create_card(db):
    card = create_card("col-backlog", "card-99", "My Card", "Some details.", db)
    assert card["id"] == "card-99"
    board = get_board(1, db)
    assert "card-99" in board["cards"]
    backlog = next(c for c in board["columns"] if c["id"] == "col-backlog")
    assert backlog["cardIds"][-1] == "card-99"


def test_update_card(db):
    result = update_card("card-1", "Updated Title", "Updated details.", db)
    assert result["title"] == "Updated Title"
    board = get_board(1, db)
    assert board["cards"]["card-1"]["title"] == "Updated Title"


def test_delete_card(db):
    assert delete_card("card-1", db) is True
    board = get_board(1, db)
    assert "card-1" not in board["cards"]
    backlog = next(c for c in board["columns"] if c["id"] == "col-backlog")
    assert "card-1" not in backlog["cardIds"]


def test_delete_nonexistent_card(db):
    assert delete_card("card-999", db) is False


def test_move_card_to_different_column(db):
    move_card("card-1", "col-done", 0, db)
    board = get_board(1, db)
    done = next(c for c in board["columns"] if c["id"] == "col-done")
    backlog = next(c for c in board["columns"] if c["id"] == "col-backlog")
    assert "card-1" in done["cardIds"]
    assert "card-1" not in backlog["cardIds"]


def test_move_card_positions_normalize(db):
    move_card("card-1", "col-done", 0, db)
    board = get_board(1, db)
    backlog = next(c for c in board["columns"] if c["id"] == "col-backlog")
    assert backlog["cardIds"] == ["card-2"]
