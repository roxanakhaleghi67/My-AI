"""Tests for the SQLite conversation log."""

from app import db


def _count_rows() -> int:
    session = db.SessionLocal()
    try:
        return session.query(db.Conversation).count()
    finally:
        session.close()


def test_init_db_is_idempotent():
    db.init_db()
    db.init_db()


def test_log_conversation_persists_a_row():
    db.init_db()
    before = _count_rows()
    db.log_conversation("ping", "pong")
    assert _count_rows() == before + 1


def test_last_row_keeps_both_sides():
    db.init_db()
    db.log_conversation("question-42", "answer-42")
    session = db.SessionLocal()
    try:
        row = session.query(db.Conversation).order_by(db.Conversation.id.desc()).first()
        assert row.user_input == "question-42"
        assert row.agent_reply == "answer-42"
    finally:
        session.close()
