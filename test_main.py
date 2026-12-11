
from datetime import datetime, timedelta

from sqlmodel import Session, select

from app.database import engine
from app.models import CalculationSession, CalculatorLog
from app import persistence


def test_basic_division(client):
    r = client.post("/calculate", json={"expr": "30/4"})
    assert r.status_code == 200
    data = r.json()
    assert data["ok"] is True
    assert abs(data["result"] - 7.5) < 1e-9


def test_percent_subtraction(client):
    r = client.post("/calculate", json={"expr": "100 - 6%"})
    assert r.status_code == 200
    data = r.json()
    assert data["ok"] is True
    assert abs(data["result"] - 94.0) < 1e-9


def test_standalone_percent(client):
    r = client.post("/calculate", json={"expr": "6%"})
    assert r.status_code == 200
    data = r.json()
    assert data["ok"] is True
    assert abs(data["result"] - 0.06) < 1e-9


def test_invalid_expr_returns_ok_false(client):
    r = client.post("/calculate", json={"expr": "2**(3"})
    assert r.status_code == 200
    data = r.json()
    assert data["ok"] is False
    assert "error" in data and data["error"] != ""


def test_operator_precedence(client):
    r = client.post("/calculate", json={"expr": "2 + 3 * 4"})
    assert r.status_code == 200
    assert r.json() == {
        "ok": True,
        "expr": "2 + 3 * 4",
        "result": 14,
        "error": ""
    }


def test_missing_expression_returns_validation_error(client):
    r = client.post("/calculate", json={})
    assert r.status_code == 422
    assert r.json()["detail"][0]["loc"] == ["body", "expr"]


def test_invalid_calculation_does_not_change_database(client):
    assert client.post("/calculate", json={"expr": "1 / 0"}).json()["ok"] is False

    with Session(engine) as db:
        assert db.exec(select(CalculatorLog)).all() == []
        assert db.exec(select(CalculationSession)).all() == []


def test_session_boundary_and_history_order(client, monkeypatch):
    start = datetime(2026, 12, 11, 12, 0, 0)
    timestamps = iter(
        [
            start,
            start + timedelta(seconds=10),
            start + timedelta(seconds=21),
        ]
    )
    monkeypatch.setattr(persistence, "utc_now", lambda: next(timestamps))

    for expression in ("1 + 1", "2 + 2", "3 + 3"):
        assert client.post(
            "/calculate", json={"expr": expression}
        ).json()["ok"] is True

    history = client.get("/history").json()
    assert [entry["expr"] for entry in history] == [
        "1 + 1",
        "2 + 2",
        "3 + 3",
    ]
    assert history[0]["session_id"] == history[1]["session_id"]
    assert history[2]["session_id"] != history[1]["session_id"]

    with Session(engine) as db:
        sessions = db.exec(
            select(CalculationSession).order_by(CalculationSession.id)
        ).all()
        assert len(sessions) == 2
        assert sessions[0].ended_at == start + timedelta(seconds=10)
        assert sessions[1].ended_at is None


def test_history_deletion_removes_sessions_and_logs(client):
    assert client.post("/calculate", json={"expr": "2 + 3"}).json()["ok"] is True

    r = client.get("/history")
    assert r.status_code == 200
    entry, = r.json()
    assert entry["expr"] == "2 + 3"
    assert entry["result"] == 5
    assert entry["timestamp"]

    r = client.delete("/history")
    assert r.status_code == 200
    assert r.json() == {"ok": True}
    assert client.get("/history").json() == []

    with Session(engine) as db:
        assert db.exec(select(CalculatorLog)).all() == []
        assert db.exec(select(CalculationSession)).all() == []
