"""Tests for the ``/chat`` endpoint with a stubbed model (no network)."""

import pytest
from fastapi.testclient import TestClient

from app import main as app_main


@pytest.fixture()
def client(monkeypatch):
    """A TestClient whose agent and logging are replaced by fakes."""

    async def fake_ask_agent(message: str, session_id: str = "default") -> str:
        return f"echo: {message} (session={session_id})"

    monkeypatch.setattr(app_main, "ask_agent", fake_ask_agent)
    monkeypatch.setattr(app_main, "log_conversation", lambda user_input, reply: None)
    return TestClient(app_main.app)


def test_chat_returns_the_model_reply(client):
    response = client.post("/chat", json={"message": "hello"})
    assert response.status_code == 200
    assert response.json() == {"reply": "echo: hello (session=default)"}


def test_chat_passes_the_session_id(client):
    response = client.post("/chat", json={"message": "hi", "session_id": "alice"})
    assert response.json()["reply"] == "echo: hi (session=alice)"


def test_chat_rejects_a_missing_message(client):
    response = client.post("/chat", json={})
    assert response.status_code == 422


def test_chat_reports_model_errors_as_500(client, monkeypatch):
    async def boom(message: str, session_id: str = "default") -> str:
        raise RuntimeError("model unavailable")

    monkeypatch.setattr(app_main, "ask_agent", boom)
    response = client.post("/chat", json={"message": "hi"})
    assert response.status_code == 500
    assert "model unavailable" in response.json()["detail"]
