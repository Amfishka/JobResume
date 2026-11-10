from .postgres_repository import PostgresTaskRepository as ptr
from .task_service import TaskService as ts
import os

repository = ptr(password=os.getenv("DB_PASSWORD", ""))
task_service = ts(repository)

def get_task_service() -> ts:
    return task_service