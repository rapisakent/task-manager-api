"""The five task endpoints (Create, Read all, Read one, Update, Delete)."""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Task, utc_now
from ..schemas import ErrorOut, Status, TaskIn, TaskOut

router = APIRouter(
    prefix="/api/v1/tasks",
    tags=["Tasks"],
    responses={400: {"model": ErrorOut, "description": "Invalid request"}},
)

DB = Annotated[Session, Depends(get_db)]
# The upper limit stops very large numbers from crashing SQLite.
TaskId = Annotated[int, Path(ge=1, le=2147483647)]
NOT_FOUND = {404: {"model": ErrorOut, "description": "Task not found"}}


def find_task(db: Session, task_id: int) -> Task:
    """Return the task or raise a 404."""
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(404, f"Task {task_id} not found")
    return task


@router.post(
    "",
    response_model=TaskOut,
    status_code=201,
    summary="Create a task",
    description="Only `title` is required. The new task's URL is in the Location header.",
)
def create_task(data: TaskIn, db: DB, response: Response):
    task = Task(**data.model_dump())
    db.add(task)
    db.commit()
    response.headers["Location"] = f"/api/v1/tasks/{task.id}"
    return task


@router.get(
    "",
    response_model=list[TaskOut],
    summary="List tasks",
    description="Returns all tasks, oldest first. Filter with `?status=`.",
)
def list_tasks(db: DB, status: Status | None = None):
    query = select(Task).order_by(Task.id)
    if status:
        query = query.where(Task.status == status.value)
    return db.scalars(query).all()


@router.get(
    "/{task_id}",
    response_model=TaskOut,
    responses=NOT_FOUND,
    summary="Get one task",
    description="Returns the task with the given id.",
)
def get_task(task_id: TaskId, db: DB):
    return find_task(db, task_id)


@router.put(
    "/{task_id}",
    response_model=TaskOut,
    responses=NOT_FOUND,
    summary="Replace a task",
    description="Full replacement: omitted optional fields return to their defaults.",
)
def update_task(task_id: TaskId, data: TaskIn, db: DB):
    task = find_task(db, task_id)
    for field, value in data.model_dump().items():
        setattr(task, field, value)
    task.updated_at = utc_now()  # set it even if no value changed
    db.commit()
    return task


@router.delete(
    "/{task_id}",
    status_code=204,
    responses=NOT_FOUND,
    summary="Delete a task",
    description="Permanently removes the task. Returns an empty body.",
)
def delete_task(task_id: TaskId, db: DB):
    db.delete(find_task(db, task_id))
    db.commit()
