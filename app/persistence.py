from datetime import datetime, timedelta, timezone

from sqlmodel import Session, select

from app.models import CalculationSession, CalculatorLog


SESSION_GAP = timedelta(seconds=10)


def utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def save_calculation(
    db: Session,
    expression: str,
    result: int | float,
) -> CalculatorLog:
    now = utc_now()
    latest_log = db.exec(
        select(CalculatorLog)
        .order_by(CalculatorLog.timestamp.desc(), CalculatorLog.id.desc())
        .limit(1)
    ).first()

    if latest_log is None:
        calculation_session = CalculationSession(started_at=now)
    elif now - latest_log.timestamp <= SESSION_GAP:
        calculation_session = latest_log.session
    else:
        calculation_session = CalculationSession(started_at=now)
        latest_log.session.ended_at = latest_log.timestamp

    log = CalculatorLog(
        expression=expression,
        result=result,
        timestamp=now,
        session=calculation_session,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log