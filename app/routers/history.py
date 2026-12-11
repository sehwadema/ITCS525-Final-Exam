
from datetime import timezone
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from app.database import get_session
from app.models import CalculationSession, CalculatorLog
from app.schemas import HistoryOut

router = APIRouter()


@router.get("/history")
def read_history(
    db: Annotated[Session, Depends(get_session)],
    limit: int = 50,
) -> list[HistoryOut]:
    logs = db.exec(
        select(CalculatorLog)
        .order_by(CalculatorLog.timestamp, CalculatorLog.id)
        .limit(limit)
    ).all()
    return [
        HistoryOut(
            id=log.id,
            session_id=log.session_id,
            expr=log.expression,
            result=log.result,
            timestamp=log.timestamp.replace(tzinfo=timezone.utc),
        )
        for log in logs
    ]


@router.delete("/history")
def clear_history(
    db: Annotated[Session, Depends(get_session)],
):
    sessions = db.exec(select(CalculationSession)).all()
    for calculation_session in sessions:
        db.delete(calculation_session)
    db.commit()
    return {"ok": True}
