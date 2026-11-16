from .task_repository import TaskRepository
from .task import Task
from my_exception.task_exception import (
    TaskNotFoundError,
    TaskEmptyTitleError,
    TaskAlreadyCompletedError,
    TaskAlreadyUnCompletedError,
)

class TaskService:
    def __init__(self, repository: TaskRepository) -> None:
        self.repository = repository

    async def get_task_by_id(self, task_id: int) -> Task | None:
        return await self.repository.get_task_by_id(task_id)

    async def complete_task(self, task_id: int) -> None:
        task = await self.repository.get_task_by_id(task_id)
        if task is not None:
            if not task.completed:
                task.mark_completed()
                await self.repository.update_task_status(task_id, task.completed)
            else:
                raise TaskAlreadyCompletedError("Задача уже имеет статус выполненной")
        else:
            raise TaskNotFoundError("Задача не найдена")

    async def uncomplete_task(self, task_id: int) -> None:
        task = await self.repository.get_task_by_id(task_id)
        if task is not None:
            if task.completed:
                task.mark_uncompleted()
                await self.repository.update_task_status(task_id, task.completed)
            else:
                raise TaskAlreadyUnCompletedError("Задача уже имеет статус невыполненной")
        else:
            raise TaskNotFoundError("Задача не найдена")

    async def delete_task(self, task_id: int) -> None:
        task = await self.repository.get_task_by_id(task_id)
        if task is not None:
            await self.repository.delete_task(task_id)
        else:
            raise TaskNotFoundError("Задача не найдена")

    async def update_task(self, task_id: int, new_title: str, new_description: str) -> None:
        task = await self.repository.get_task_by_id(task_id)
        if task is not None:
            new_title = new_title.strip()
            if new_title != "":
                if task.title != new_title or task.description != new_description:
                    await self.repository.update_task(task_id, new_title, new_description)
            else:
                raise TaskEmptyTitleError("Название задачи не может быть пустым")
        else:
            raise TaskNotFoundError("Задача не найдена")

    async def add_task(self, task: Task) -> None:
        task.title = task.title.strip()
        if task.title != "":
            await self.repository.add_task(task)
        else:
            raise TaskEmptyTitleError("Название задачи не может быть пустым")

    async def get_tasks_count(self) -> int:
        return await self.repository.get_tasks_count()

    async def get_all_tasks(self) -> list[Task]:
        return await self.repository.get_all_tasks()

    async def search_tasks_by_title(self, title: str) -> list[Task]:
        return await self.repository.search_tasks_by_title(title)

    async def get_tasks_by_status(self, status: bool) -> list[Task]:
        return await self.repository.get_tasks_by_status(status)

    async def get_tasks_sorted_by_title(self) -> list[Task]:
        return await self.repository.get_tasks_sorted_by_title()

    async def get_tasks_page(self, limit: int, offset: int) -> list[Task]:
        return await self.repository.get_tasks_page(limit, offset)
