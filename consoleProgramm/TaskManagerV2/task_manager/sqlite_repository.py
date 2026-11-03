from . import my_database as db
from .task_repository import TaskRepository
from .task import Task
import sqlite3
from typing import Optional

class SQLiteTaskRepository(TaskRepository):
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def get_task_by_id(self, task_id: int) -> Optional[Task]:
        return db.get_task_by_id(self.conn, task_id)

    def add_task(self, task: Task) -> None:
        db.add_task(self.conn, task)
    
    def delete_task(self, task_id: int) -> None:
        db.delete_task(self.conn, task_id)

    def update_task(self, task_id: int, new_title: str, new_description: str) -> None:
        db.update_task(self.conn, task_id, new_title, new_description)

    def update_task_status(self, task_id: int, completed: bool) -> None:
        db.update_task_status(self.conn, task_id, completed)

    def get_all_tasks(self) -> list[Task]:
        return db.get_all_tasks(self.conn)

    def search_tasks_by_title(self, title: str) -> list[Task]:
        return db.search_tasks_by_title(self.conn, title)

    def get_tasks_by_status(self, completed: bool) -> list[Task]:
        return db.get_tasks_by_status(self.conn, completed)

    def get_tasks_sorted_by_title(self) -> list[Task]:
        return db.get_tasks_sorted_by_title(self.conn)

    def get_tasks_page(self, limit: int, offset: int) -> list[Task]:
        return db.get_tasks_page(self.conn, limit, offset)

    def get_tasks_count(self) -> int:
        return db.get_tasks_count(self.conn)
        