from .postgres_repository import PostgresTaskRepository as ptr
from .task_service import TaskService as ts
import os

repository = ptr(
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "5432")),
    dbname=os.getenv("DB_NAME", "task_manager"),
    user=os.getenv("DB_USER", "task_user"),
    password=os.getenv("DB_PASSWORD", "")
)
task_service = ts(repository)

def get_task_service() -> ts:
    return task_service

def initialize_database() -> None:
    repository.initialize_database()