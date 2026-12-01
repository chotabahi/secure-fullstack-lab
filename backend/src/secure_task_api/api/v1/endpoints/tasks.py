from datetime import datetime
from enum import Enum, StrEnum

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from secure_task_api.api.v1.dependencies import get_current_user
from secure_task_api.core.database import get_db
from secure_task_api.models import Task, User

router = APIRouter(prefix="/tasks", tags=["tasks"])


class TaskStatus(StrEnum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"


class TaskPriority(StrEnum):
    low = "low"
    medium = "medium"
    high = "high"


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=10_000)
    status: TaskStatus = TaskStatus.todo
    priority: TaskPriority = TaskPriority.medium


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=10_000)
    status: TaskStatus | None = None
    priority: TaskPriority | None = None


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    description: str | None
    status: str
    priority: str
    created_at: datetime
    updated_at: datetime


def get_owned_task(db: Session, task_id: str, user_id: str) -> Task:
    task = db.scalar(select(Task).where(Task.id == task_id, Task.owner_id == user_id))
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.get("", response_model=list[TaskResponse])
def list_tasks(
    status_filter: TaskStatus | None = Query(default=None, alias="status"),
    priority: TaskPriority | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[Task]:
    query = select(Task).where(Task.owner_id == user.id)
    if status_filter is not None:
        query = query.where(Task.status == status_filter.value)
    if priority is not None:
        query = query.where(Task.priority == priority.value)
    query = query.order_by(Task.created_at.desc()).limit(limit).offset(offset)
    return list(db.scalars(query).all())


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Task:
    task = Task(
        owner_id=user.id,
        title=payload.title.strip(),
        description=payload.description,
        status=payload.status.value,
        priority=payload.priority.value,
    )
    if not task.title:
        raise HTTPException(status_code=422, detail="Title cannot be blank")

    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.get("/{task_id}", response_model=TaskResponse)
def read_task(
    task_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Task:
    return get_owned_task(db, task_id, user.id)


@router.patch("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: str,
    payload: TaskUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Task:
    changes = payload.model_dump(exclude_unset=True)
    if not changes or any(
        value is None and key != "description" for key, value in changes.items()
    ):
        raise HTTPException(status_code=422, detail="Provide valid fields to update")

    task = get_owned_task(db, task_id, user.id)
    for key, value in changes.items():
        setattr(task, key, value.value if isinstance(value, Enum) else value)

    if not task.title.strip():
        raise HTTPException(status_code=422, detail="Title cannot be blank")

    task.title = task.title.strip()
    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Response:
    task = get_owned_task(db, task_id, user.id)
    db.delete(task)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
