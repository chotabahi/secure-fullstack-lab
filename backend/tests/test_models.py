import pytest
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from secure_task_api.core.database import Base
from secure_task_api.models import Task, User


def test_user_can_own_tasks() -> None:
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        user = User(email="owner@example.com", password_hash="test-only-hash")
        task = Task(title="First task", owner=user)

        session.add(user)
        session.commit()
        session.refresh(task)

        assert task.owner_id == user.id
        assert task.owner.email == "owner@example.com"
        assert task.status == "todo"
        assert task.priority == "medium"

    engine.dispose()


def test_task_constraints_reject_invalid_status() -> None:
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        user = User(email="owner@example.com", password_hash="test-only-hash")
        session.add(user)
        session.flush()

        session.add(Task(title="Bad status", owner_id=user.id, status="unknown"))
        with pytest.raises(IntegrityError):
            session.commit()

    engine.dispose()
