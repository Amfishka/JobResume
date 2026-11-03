from typing import Protocol, Optional
from .task import Task

class TaskRepository(Protocol):

    def get_task_by_id(self, task_id: int) -> Optional[Task]:
        ...

    def add_task(self, task: Task) -> None:
        ...

    def delete_task(self, task_id: int) -> None:
        ...

    def update_task(self, task_id: int, new_title: str, new_description: str) -> None:
        ...

    def update_task_status(self, task_id: int, completed: bool) -> None:
        ...

    def get_all_tasks(self) -> list[Task]:
        ...

    def search_tasks_by_title(self, title: str) -> list[Task]:
        ...

    def get_tasks_by_status(self, completed: bool) -> list[Task]:
        ...

    def get_tasks_sorted_by_title(self) -> list[Task]:
        ...

    def get_tasks_page(self, limit: int, offset: int) -> list[Task]:
        ...

    def get_tasks_count(self) -> int:
        ...
    