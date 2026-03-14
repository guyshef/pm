from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.db import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/api/hello")
async def hello():
    return {"message": "Hello from the API", "status": "success"}


app.mount("/", StaticFiles(directory="static", html=True), name="static")
