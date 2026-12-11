import os

import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, Session


os.environ["DATABASE_URL"] = "sqlite://"

from app.database import engine, get_session
from app.main import app


@pytest.fixture
def client():
    SQLModel.metadata.drop_all(engine)
    SQLModel.metadata.create_all(engine)

    def override_get_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        SQLModel.metadata.drop_all(engine)