from itertools import islice
from typing import Optional
from task_manager.task import Task
from task_manager.task_repository import TaskRepository
import re


name_fake = "Sasa"
name_empty = ""
name_with_space = "   Изучить Python  "
description_empty = ""
name_task = "Изучить Python"
description_task = "Разобраться с Python"
name_task2 = "Изучить FastAPI"
description_task2 = "Разобраться с FastAPI"
name_task3 = "Изучить Django"
description_task3 = "Разобраться с Django"
name_task4 = "Изучить Pytest"
description_task4 = "Разобраться с Pytest"
name_task5 = "Изучить Асинхронное программирование"
description_task5 = "Разобраться с Асинхронным программированием"
name_task6 = "Изучить Ещё что-то"
description_task6 = "Разобраться с Чем-то"
name_special = "%py\\py_"

class FakeRepository(TaskRepository):
    def __init__(self, tasks : list[Task] | None = None) -> None:
        self.fake_bd : dict[int, Task] = {}
        if tasks is not None:
            for i, task in enumerate(tasks, start=1):
                task.id = i
                self.fake_bd[i] = task

    async def get_task_by_id(self, task_id: int) -> Optional[Task]:
        return self.fake_bd.get(task_id, None)

    async def add_task(self, task: Task) -> None:
        new_id = max(self.fake_bd.keys(), default=0) + 1
        task.id = new_id
        self.fake_bd[new_id] = task

    async def delete_task(self, task_id: int) -> None:
        if task_id in self.fake_bd:
            del self.fake_bd[task_id]

    async def update_task(self, task_id: int, new_title: str, new_description: str) -> None:
        if task_id in self.fake_bd:
            task = self.fake_bd[task_id]
            task.title = new_title
            task.description = new_description

    async def update_task_status(self, task_id: int, completed: bool) -> None:
        if task_id in self.fake_bd:
            task = self.fake_bd[task_id]
            task.completed = completed

    async def get_all_tasks(self) -> list[Task]:
        return list(self.fake_bd.values())


    async def search_tasks_by_title(self, title: str) -> list[Task]:
        return [task for task in self.fake_bd.values() if title.lower() in task.title.lower()]


    async def get_tasks_by_status(self, completed: bool) -> list[Task]:
        return [task for task in self.fake_bd.values() if task.completed == completed]

    async def get_tasks_sorted_by_title(self) -> list[Task]:
        return sorted(self.fake_bd.values(), key=lambda task: task.title)

    async def get_tasks_page(self, limit: int, offset: int) -> list[Task]:
        return list(islice(self.fake_bd.values(), offset, offset + limit))

    async def get_tasks_count(self) -> int:
        return len(self.fake_bd)