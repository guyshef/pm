import json
import os
import uuid

from app import db

USER_ID = 1

SYSTEM_PROMPT = """You are a Kanban board assistant. Help users manage their board.

When performing board actions, respond ONLY with valid JSON:
{
  "reply": "Your friendly conversational response",
  "actions": []
}

Available action types:
- {"type": "move_card", "card_id": "...", "to_column_id": "...", "position": 0}
- {"type": "create_card", "column_id": "...", "title": "...", "details": "..."}
- {"type": "delete_card", "card_id": "..."}
- {"type": "rename_column", "column_id": "...", "title": "..."}

If no board changes are needed, use an empty actions array.
Always respond with valid JSON only — no markdown, no code blocks."""


def chat(message: str, history: list, db_path: str) -> dict:
    """Send a message to the AI, apply any board actions, return reply + updated board."""
    board = db.get_board(USER_ID, db_path)
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return {"reply": _mock_reply(), "board": board}
    return _anthropic_chat(message, board, history, db_path, api_key)


def _mock_reply() -> str:
    return (
        "I'm running in mock mode — no API key is configured. "
        "Add ANTHROPIC_API_KEY to a .env file at the project root and restart "
        "the server to enable real AI. I can move cards, create tasks, "
        "delete cards, and rename columns."
    )


def _anthropic_chat(message: str, board: dict, history: list, db_path: str, api_key: str) -> dict:
    import anthropic  # lazy import — app starts fine without the package

    client = anthropic.Anthropic(api_key=api_key)
    board_context = f"Current board state:\n{json.dumps(board, indent=2)}"

    messages = [
        *history,
        {"role": "user", "content": f"{board_context}\n\nUser: {message}"},
    ]

    response = client.messages.create(
        model=os.getenv("AI_MODEL", "claude-haiku-4-5-20251001"),
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=messages,
    )

    content = response.content[0].text.strip()

    try:
        data = json.loads(content)
        reply = data.get("reply", content)
        actions = data.get("actions", [])
    except (json.JSONDecodeError, KeyError):
        reply = content
        actions = []

    _apply_actions(actions, db_path)
    updated_board = db.get_board(USER_ID, db_path)
    return {"reply": reply, "board": updated_board}


def _apply_actions(actions: list, db_path: str) -> None:
    for action in actions:
        t = action.get("type")
        try:
            if t == "move_card":
                db.move_card(action["card_id"], action["to_column_id"], action.get("position", 0), db_path)
            elif t == "create_card":
                card_id = f"card-{uuid.uuid4().hex[:8]}"
                db.create_card(action["column_id"], card_id, action["title"], action.get("details", ""), db_path)
            elif t == "delete_card":
                db.delete_card(action["card_id"], db_path)
            elif t == "rename_column":
                db.update_column_title(action["column_id"], action["title"], db_path)
        except Exception:
            pass  # skip invalid actions silently
