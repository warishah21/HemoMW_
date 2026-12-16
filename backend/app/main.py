from contextlib import asynccontextmanager
from fastapi import FastAPI
from . import authenticate,users
from .db import Base,engine

@asynccontextmanager
async def lifespan(app:FastAPI):
    Base.metadata.create_all(engine)
    yield
app = FastAPI(title="HemoMW API", lifespan=lifespan)
app.include_router(authenticate.router)
app.include_router(users.router)

@app.get("/api/health")
def health():
    return {"status": "ok"}
