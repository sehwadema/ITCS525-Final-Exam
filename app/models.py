from datetime import datetime

from sqlalchemy import Column, DateTime, Float
from sqlmodel import Field, Relationship, SQLModel


class CalculationSession(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    started_at: datetime = Field(
        sa_column=Column(DateTime, nullable=False)
    )
    ended_at: datetime | None = Field(
        default=None,
        sa_column=Column(DateTime, nullable=True),
    )

    logs: list["CalculatorLog"] = Relationship(
        back_populates="session",
        cascade_delete=True,
    )


class CalculatorLog(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    expression: str
    result: float = Field(sa_column=Column(Float, nullable=False))
    timestamp: datetime = Field(
        sa_column=Column(DateTime, nullable=False)
    )
    session_id: int = Field(
        foreign_key="calculationsession.id",
        nullable=False,
    )

    session: CalculationSession = Relationship(back_populates="logs")