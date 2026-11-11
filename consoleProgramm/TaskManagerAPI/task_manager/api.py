from pydantic import BaseModel, Field
from fastapi import FastAPI, HTTPException, Depends, Query
from typing import Annotated
from .dependencies import get_task_service, initialize_database
from .task_service import TaskService
from .task import Task
from contextlib import asynccontextmanager
from my_exception.task_exception import (
    TaskNotFoundError,
    TaskEmptyTitleError,
    TaskAlreadyCompletedError,
    TaskAlreadyUnCompletedError,
)

TaskServiceDep = Annotated[TaskService, Depends(get_task_service)]

class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(max_length=2000)
    completed: bool = False

class TaskResponse(BaseModel):
    id: int
    title: str
    description: str
    completed: bool
    model_config = {"from_attributes": True}

class TaskUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(max_length=2000)

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield

app = FastAPI(
    title="Task Manager API",
    description="REST API for task management",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}

@app.get("/tasks", response_model=list[TaskResponse])
def get_tasks(service: TaskServiceDep):
    return service.get_all_tasks()

@app.post("/tasks", response_model=TaskResponse, status_code=201)
def create_task(task_data: TaskCreate, service: TaskServiceDep):
    task = Task(
        title=task_data.title,
        description=task_data.description,
        completed=task_data.completed
    )
    service.add_task(task)
    return task

@app.get("/tasks/status/", response_model=list[TaskResponse])
def get_tasks_by_status(completed: bool, service: TaskServiceDep):
    return service.get_tasks_by_status(completed)

@app.get("/tasks/search", response_model=list[TaskResponse])
def search_tasks_by_title(service: TaskServiceDep,
                          title: str = Query(min_length=1, max_length=200)):
    return service.search_tasks_by_title(title)

@app.get("/tasks/sorted", response_model=list[TaskResponse])
def get_tasks_sorted_by_title(service: TaskServiceDep):
    return service.get_tasks_sorted_by_title()

@app.get("/tasks/page", response_model=list[TaskResponse])
def get_tasks_page(service: TaskServiceDep,
                   limit: int = Query(ge=1, le=100),
                   offset: int = Query(ge=0)):
    return service.get_tasks_page(limit, offset)

@app.get("/tasks/count")
def get_tasks_count(service: TaskServiceDep):
    return service.get_tasks_count()


@app.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, service: TaskServiceDep):
    task = service.get_task_by_id(task_id)
    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )
    return task

@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int, service: TaskServiceDep) -> None:
    try:
        service.delete_task(task_id)
    except TaskNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

@app.put("/tasks/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, task_data: TaskUpdate, service: TaskServiceDep):
    try:
        service.update_task(task_id, task_data.title, task_data.description)
    except TaskNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )
    except TaskEmptyTitleError:
            raise HTTPException(
                status_code=400,
                detail="invalid task data"
            )
    return service.get_task_by_id(task_id)

@app.patch("/tasks/{task_id}/completed", status_code=204)
def update_task_completed(task_id: int, service: TaskServiceDep):
    try:
        service.complete_task(task_id)
    except TaskNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )
    except TaskAlreadyCompletedError:
        raise HTTPException(
            status_code=400,
            detail="task already completed"
        )
@app.patch("/tasks/{task_id}/uncompleted", status_code=204)
def update_task_uncompleted(task_id: int, service: TaskServiceDep):
    try:
        service.uncomplete_task(task_id)
    except TaskNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )
    except TaskAlreadyUnCompletedError:
        raise HTTPException(
            status_code=400,
            detail="task already uncompleted"
        )
