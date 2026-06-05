from typing import Literal

from fastapi import APIRouter, HTTPException

from app.models import TodoCreate, TodoResponse, TodoUpdate
from app.repositories import todo_repository as repo

router = APIRouter(prefix="/api")


@router.get("/todos", response_model=list[TodoResponse])
def list_todos(status: Literal["pending", "done"] | None = None):
    return repo.get_all(status)


@router.get("/todos/{todo_id}", response_model=TodoResponse)
def get_todo(todo_id: int):
    todo = repo.get_by_id(todo_id)
    if todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo


@router.post("/todos", response_model=TodoResponse, status_code=201)
def create_todo(payload: TodoCreate):
    return repo.create(payload.title, payload.description)


@router.patch("/todos/{todo_id}", response_model=TodoResponse)
def update_todo(todo_id: int, payload: TodoUpdate):
    fields = payload.model_dump(exclude_none=True)
    updated = repo.update(todo_id, fields)
    if updated is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return updated


@router.delete("/todos/{todo_id}", status_code=204)
def delete_todo(todo_id: int):
    deleted = repo.delete(todo_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Todo not found")
