from fastapi import FastAPI
from contextlib import asynccontextmanager

from .database import engine, Base
from . import models
from .routers.auth import router as auth_router
from .routers.todos import router as todos_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # startup
    Base.metadata.create_all(bind=engine)
    yield
    # shutdown (nanti bisa dipakai)


app = FastAPI(
    title="Todo API",
    lifespan=lifespan
)


@app.get("/ping")
def ping():
    return {"status": "ok"}
