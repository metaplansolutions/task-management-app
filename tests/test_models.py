"""Tests for SQLAlchemy models."""

import sys
import os

# Ensure project root is on the path when running from any directory.
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from sqlalchemy.orm import Session
from models import Base, Task, User
from db import init_db


def test_create_task(tmp_path):
    engine = init_db(f"sqlite:///{tmp_path}/test.db")
    with Session(engine) as session:
        task = Task(title="Test Task", category="work", priority="high", status="todo")
        session.add(task)
        session.commit()
        assert task.id is not None
        assert task.status == "todo"


def test_create_user(tmp_path):
    engine = init_db(f"sqlite:///{tmp_path}/test.db")
    with Session(engine) as session:
        user = User(username="testuser")
        user.set_password("secret123")
        session.add(user)
        session.commit()
        assert user.check_password("secret123") is True
        assert user.check_password("wrong") is False


def test_task_defaults(tmp_path):
    engine = init_db(f"sqlite:///{tmp_path}/test.db")
    with Session(engine) as session:
        task = Task(title="Minimal Task")
        session.add(task)
        session.commit()
        assert task.category == "general"
        assert task.priority == "medium"
        assert task.status == "todo"
        assert task.created_at is not None


def test_user_uniqueness(tmp_path):
    import pytest
    from sqlalchemy.exc import IntegrityError

    engine = init_db(f"sqlite:///{tmp_path}/test.db")
    with Session(engine) as session:
        u1 = User(username="duplicate")
        u1.set_password("pass1")
        session.add(u1)
        session.commit()

    with pytest.raises(IntegrityError):
        with Session(engine) as session:
            u2 = User(username="duplicate")
            u2.set_password("pass2")
            session.add(u2)
            session.commit()
