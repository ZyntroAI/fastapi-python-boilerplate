from __future__ import annotations

import os
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select

from db import create_db_and_tables, get_session
from models import Task, TaskCreate, TaskPublic
from security import get_current_user


@asynccontextmanager
async def lifespan(_app: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(title="My FastAPI Web App", lifespan=lifespan)

# ระบุ Origin ชัดเจน ห้ามใช้ ["*"] เมื่อ allow_credentials=True
origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-CSRF-Token"],
)

# Deny-by-default: ทุก Route ใน Router นี้ต้องผ่าน get_current_user
tasks_router = APIRouter(
    prefix="/api/tasks",
    tags=["tasks"],
    dependencies=[Depends(get_current_user)],
)


@tasks_router.get("", response_model=list[TaskPublic])
def list_tasks(
    session: Annotated[Session, Depends(get_session)],
    username: Annotated[str, Depends(get_current_user)],
):
    stmt = select(Task).where(Task.owner_username == username)
    return session.exec(stmt).all()


@tasks_router.post("", response_model=TaskPublic, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    session: Annotated[Session, Depends(get_session)],
    username: Annotated[str, Depends(get_current_user)],
):
    task = Task(**payload.model_dump(), owner_username=username)
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


@tasks_router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    session: Annotated[Session, Depends(get_session)],
    username: Annotated[str, Depends(get_current_user)],
):
    task = session.get(Task, task_id)
    if not task or task.owner_username != username:
        raise HTTPException(status_code=404, detail="Task not found")
    session.delete(task)
    session.commit()


app.include_router(tasks_router)
