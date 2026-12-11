
import re

from fastapi import HTTPException
from app.schemas import ExpressionIn


# Percentage expansion
_percent_pair = re.compile(r"""
    (?P<a>\d+(?:\.\d+)?)
    \s*(?P<op>[+\-*/])\s*
    (?P<b>\d+(?:\.\d+)?)%
""", re.VERBOSE)

_number_percent = re.compile(r"(?P<n>\d+(?:\.\d+)?)%")


def expand_percent(expression: ExpressionIn) -> str:
    try:
        s = expression.expr

        while True:
            m = _percent_pair.search(s)
            if not m:
                break

            a, op, b = m.group("a", "op", "b")

            if op in "+-":
                repl = f"{a} {op} (({b}/100)*{a})"
            elif op == "*":
                repl = f"{a} * ({b}/100)"
            else:
                repl = f"{a} / ({b}/100)"

            s = s[:m.start()] + repl + s[m.end():]

        s = _number_percent.sub(
            lambda m: f"({m.group('n')}/100)", s
        )

        return s

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        ) from e
