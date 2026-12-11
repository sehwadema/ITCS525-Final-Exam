
from typing import Annotated

from fastapi import APIRouter, Depends
from asteval import Interpreter
from sqlmodel import Session

from app.schemas import ExpressionIn
from app.database import get_session
from app.dependencies import expand_percent
from app.persistence import save_calculation

router = APIRouter()


@router.post("/calculate")
def calculate(
    expression: ExpressionIn,
    code: Annotated[str, Depends(expand_percent)],
    db: Annotated[Session, Depends(get_session)],
):
    expr = expression.expr

    try:
        evaluator = Interpreter()
        result = evaluator(code)

        if evaluator.error:
            raise ValueError(str(evaluator.error[0].get_error()))

        save_calculation(db, expr, result)

        return {
            "ok": True,
            "expr": expr,
            "result": result,
            "error": ""
        }

    except Exception as e:
        db.rollback()
        return {
            "ok": False,
            "expr": expr,
            "result": None,
            "error": str(e)
        }
