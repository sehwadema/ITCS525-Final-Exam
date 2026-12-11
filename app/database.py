import os

from sqlalchemy.pool import StaticPool
from sqlmodel import Session, create_engine


DATABASE_URL = os.environ["DATABASE_URL"]

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    connect_args={"check_same_thread": False}
    if DATABASE_URL.startswith("sqlite")
    else {},
    poolclass=StaticPool if DATABASE_URL == "sqlite://" else None,
)


def get_session():
    with Session(engine) as session:
        yield session