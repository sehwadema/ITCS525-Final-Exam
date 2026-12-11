from contextlib import asynccontextmanager

from sqlalchemy import text
from sqlmodel import SQLModel

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine
from app.models import CalculationSession, CalculatorLog
from app.routers import calculator, history


@asynccontextmanager
async def lifespan(app: FastAPI):
    SQLModel.metadata.create_all(engine)
    yield


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(calculator.router)
app.include_router(history.router)

@app.get("/")
def read_root():
    return {"message": "FastAPI + MySQL running!"}


@app.get("/test-db")
def test_db():
    with engine.connect() as conn:
        return {
            "db_result": conn.execute(
                text("SELECT 1")
            ).scalar_one()
        }