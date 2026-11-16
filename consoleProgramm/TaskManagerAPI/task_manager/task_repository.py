from typing import Protocol, Optional
from .task import Task

class TaskRepository(Protocol):

    async def get_task_by_id(self, task_id: int) -> Optional[Task]:
        ...

    async def add_task(self, task: Task) -> None:
        ...

    async def delete_task(self, task_id: int) -> None:
        ...

    async def update_task(self, task_id: int, new_title: str, new_description: str) -> None:
        ...

    async def update_task_status(self, task_id: int, completed: bool) -> None:
        ...

    async def get_all_tasks(self) -> list[Task]:
        ...

    async def search_tasks_by_title(self, title: str) -> list[Task]:
        ...

    async def get_tasks_by_status(self, completed: bool) -> list[Task]:
        ...

    async def get_tasks_sorted_by_title(self) -> list[Task]:
        ...

    async def get_tasks_page(self, limit: int, offset: int) -> list[Task]:
        ...

    async def get_tasks_count(self) -> int:
        ...
