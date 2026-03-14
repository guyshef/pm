from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

app = FastAPI()


@app.get("/api/hello")
async def hello():
    return {"message": "Hello from the API", "status": "success"}


app.mount("/", StaticFiles(directory="static", html=True), name="static")
