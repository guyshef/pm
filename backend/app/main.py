import os
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app import ai, db
from app.db import get_db_path, init_db

USER_ID = 1


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db(os.getenv("DB_PATH", "pm.db"))
    yield


app = FastAPI(lifespan=lifespan)


# --- Request models ---

class UpdateColumnRequest(BaseModel):
    title: str


class CreateCardRequest(BaseModel):
    id: str
    column_id: str
    title: str
    details: str = ""


class UpdateCardRequest(BaseModel):
    title: str
    details: str


class MoveCardRequest(BaseModel):
    column_id: str
    position: int


class ChatRequest(BaseModel):
    message: str
    history: list = []


# --- Board ---

@app.get("/api/board")
async def get_board(path: str = Depends(get_db_path)):
    return db.get_board(USER_ID, path)


# --- Columns ---

@app.patch("/api/columns/{column_id}")
async def update_column(
    column_id: str, body: UpdateColumnRequest, path: str = Depends(get_db_path)
):
    result = db.update_column_title(column_id, body.title, path)
    if result is None:
        raise HTTPException(status_code=404, detail="Column not found")
    return result


# --- Cards ---

@app.post("/api/cards", status_code=201)
async def create_card(body: CreateCardRequest, path: str = Depends(get_db_path)):
    return db.create_card(body.column_id, body.id, body.title, body.details, path)


@app.patch("/api/cards/{card_id}")
async def update_card(
    card_id: str, body: UpdateCardRequest, path: str = Depends(get_db_path)
):
    result = db.update_card(card_id, body.title, body.details, path)
    if result is None:
        raise HTTPException(status_code=404, detail="Card not found")
    return result


@app.delete("/api/cards/{card_id}", status_code=204)
async def delete_card(card_id: str, path: str = Depends(get_db_path)):
    if not db.delete_card(card_id, path):
        raise HTTPException(status_code=404, detail="Card not found")


@app.post("/api/chat")
async def chat_endpoint(body: ChatRequest, path: str = Depends(get_db_path)):
    return ai.chat(body.message, body.history, path)


@app.patch("/api/cards/{card_id}/move")
async def move_card(
    card_id: str, body: MoveCardRequest, path: str = Depends(get_db_path)
):
    if not db.move_card(card_id, body.column_id, body.position, path):
        raise HTTPException(status_code=404, detail="Card not found")
    return db.get_board(USER_ID, path)


app.mount("/", StaticFiles(directory="static", html=True), name="static")
