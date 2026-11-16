from pydantic import BaseModel, Field
from fastapi import FastAPI, HTTPException, Depends, Query, Request
from fastapi.responses import JSONResponse
from typing import Annotated
from .dependencies import get_task_service
from .task_service import TaskService
from .task import Task
from contextlib import asynccontextmanager
from logger import logger
from .database import engine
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
    logger.info("Application starting")

    logger.info("Database initialized")
    yield
    await engine.dispose()
    logger.info("Application shutting down")

app = FastAPI(
    title="Task Manager API",
    description="REST API for task management",
    version="1.0.0",
    lifespan=lifespan
)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Unexpected error: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal Server Error"}
    )

@app.exception_handler(TaskNotFoundError)
async def task_not_found_handler(request: Request, exc: TaskNotFoundError):
    return JSONResponse(
        status_code=404,
        content={"detail": "Task not found"}
    )
@app.exception_handler(TaskAlreadyCompletedError)
async def task_already_completed_handler(request: Request, exc: TaskAlreadyCompletedError):
    return JSONResponse(
        status_code=400,
        content={"detail": "task already completed"}
    )

@app.exception_handler(TaskAlreadyUnCompletedError)
async def task_already_uncompleted_handler(request: Request, exc: TaskAlreadyUnCompletedError):
    return JSONResponse(
        status_code=400,
        content={"detail": "task already uncompleted"}
    )

@app.exception_handler(TaskEmptyTitleError)
async def task_empty_title_handler(request: Request, exc: TaskEmptyTitleError):
    return JSONResponse(
        status_code=400,
        content={"detail": "invalid task data"}
    )

@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}

@app.get(path="/tasks",
        response_model=list[TaskResponse],
        summary="Просмотр всех задач",
        description="Просмотр всех задач, добавленных в бд",
        response_description="Задачи показаны")
async def get_tasks(service: TaskServiceDep):
    return await service.get_all_tasks()

@app.post(path="/tasks",
        response_model=TaskResponse,
        status_code=201,
        summary="Создание задачи",
        description="Создание задачи  и добавление в бд",
        responses={
            422 : {"description" : "Ошибка валидации входных данных"}
        },
        response_description="Задача успешно создана"
)
async def create_task(task_data: TaskCreate, service: TaskServiceDep):
    task = Task(
        title=task_data.title,
        description=task_data.description,
        completed=task_data.completed
    )
    await service.add_task(task)
    return task

@app.get(
        path="/tasks/status/",
        response_model=list[TaskResponse],
        summary="Получить задачи с определённым статусом",
        description="Получение списка задач по статусу выполнения (completed)",
        responses= {
            200 : {"description" : "Задачи получены"},
            422 : {"description" : "Некорректный тип completed"}
        }
)
async def get_tasks_by_status(completed: bool, service: TaskServiceDep):
    return await service.get_tasks_by_status(completed)

@app.get(
        path="/tasks/search",
        response_model=list[TaskResponse],
        summary="Поиск задач по подстроке в названии",
        description="Получение списка задач по названию (title)",
        responses= {
            200 : {"description" : "Задачи получены"},
            422 : {"description" : "Некорректный title (Минимальная длина строки - 1 символ, максимальная - 200)"}
        }
)
async def search_tasks_by_title(service: TaskServiceDep,
                          title: str = Query(min_length=1, max_length=200)):
    return await service.search_tasks_by_title(title)

@app.get(
        path="/tasks/sorted",
        response_model=list[TaskResponse],
        summary="Список задач, отсортированный по названию",
        description="Получение списка задач отсортированными по title",
        responses= {
            200 : {"description" : "Задачи получены"}
        }
)
async def get_tasks_sorted_by_title(service: TaskServiceDep):
    return await service.get_tasks_sorted_by_title()

@app.get(
        path="/tasks/page",
        response_model=list[TaskResponse],
        summary="Получить страницу с задачами",
        description="Получение страницы задач. limit — максимальное количество задач на странице, offset — количество задач, которые необходимо пропустить",
        responses= {
            200 : {"description" : "Задачи получены"},
            422 : {"description" : "Ошибка валидации. limit должен быть от 1 до 100, offset - от 0"}
        }
)
async def get_tasks_page(service: TaskServiceDep,
                   limit: int = Query(ge=1, le=100),
                   offset: int = Query(ge=0)):
    return await service.get_tasks_page(limit, offset)

@app.get(
        path="/tasks/count",
        summary="Получить количество задач",
        description="Получить количество задач",
        response_description="Количество задач в базе данных"
)

async def get_tasks_count(service: TaskServiceDep):
    return await service.get_tasks_count()

@app.get(path="/tasks/{task_id}",
        response_model=TaskResponse,
        summary="Получение задачи",
        description="Получение задачи по id",
        responses= {
            200 : {"description" : "Задача найдена"},
            404 : {"description" : "Задача не найдена"},
            422 : {"description" : "Некорректный тип id"}
        }
)
async def get_task(task_id: int, service: TaskServiceDep):
    task = await service.get_task_by_id(task_id)
    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )
    return task

@app.delete(
        path="/tasks/{task_id}",
        status_code=204,
        summary="Удаление задачи",
        description="Удаление задачи по id",
        responses= {
            204 : {"description" : "Задача удалена"},
            404 : {"description" : "Задача не найдена"},
            422 : {"description" : "Некорректный тип id"}
        }
)
async def delete_task(task_id: int, service: TaskServiceDep) -> None:
    await service.delete_task(task_id)

@app.put(
        path="/tasks/{task_id}",
        response_model=TaskResponse,
        summary="Обновление задачи",
        description="Обновление задачи по id, с указанием нового названия и описания",
        responses= {
            200 : {"description" : "Задача обновлена"},
            404 : {"description" : "Задача не найдена"},
            422 : {"description" : "Ошибка валидации входных данных или task_id"}
        }
)
async def update_task(task_id: int, task_data: TaskUpdate, service: TaskServiceDep):
    await service.update_task(task_id, task_data.title, task_data.description)
    return await service.get_task_by_id(task_id)

@app.patch(
        path="/tasks/{task_id}/completed",
        status_code=204,
        summary="Отметить задачу выполненой",
        description="Изменение статуса задачи на выполненный по её id",
        responses= {
            204 : {"description" : "Статус задачи изменён на выполненный"},
            400 : {"description" : "Задача уже выполнена"},
            404 : {"description" : "Задача не найдена"},
            422 : {"description" : "Некорректный тип id"}
        }
)
async def update_task_completed(task_id: int, service: TaskServiceDep):
    await service.complete_task(task_id)

@app.patch(
        path="/tasks/{task_id}/uncompleted",
        status_code=204,
        summary="Отметить задачу невыполненой",
        description="Изменение статуса задачи на невыполненный по её id",
        responses= {
            204 : {"description" : "Статус задачи изменён на невыполненный"},
            400 : {"description" : "Задача уже невыполнена"},
            404 : {"description" : "Задача не найдена"},
            422 : {"description" : "Некорректный тип id"}
        }
)
async def update_task_uncompleted(task_id: int, service: TaskServiceDep):
    await service.uncomplete_task(task_id)

