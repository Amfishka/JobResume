from .task_repository import TaskRepository
from .task import Task
import sqlite3
from typing import Optional

class SQLiteTaskRepository(TaskRepository):
    DEFAULT_DB_NAME = "tasks.db"
    def __init__(self, db_name: str = "" ) -> None:
        self.db_name = db_name if db_name != "" else self.DEFAULT_DB_NAME
        self.conn = sqlite3.connect(self.db_name)
        self.conn.create_function("LOWER", 1, lambda s: s.lower())

    def initialize_database(self) -> None:
        self.create_table()

    def close_connection(self) -> None:
        self.conn.close()

    def create_table(self) -> None:
        cursor = self.conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                completed INTEGER NOT NULL DEFAULT 0
            );
        ''')
        self.conn.commit()
    
    def row_to_task(self, row: str) -> Task:
        return Task(
            row[1],
            row[2],
            bool(row[3]),
            id = row[0]
        )

    def get_task_by_id(self, task_id: int) -> Optional[Task]:
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM tasks
            WHERE id = ?
        ''', (task_id,))
        task = cursor.fetchone()
        if task is not None:
            return self.row_to_task(task)
        else:
            return None 

    def add_task(self, task: Task) -> None:
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO tasks (title, description, completed)
            VALUES (?, ?, ?);
        ''', (task.title, task.description, task.completed))
        task.id = cursor.lastrowid
        self.conn.commit()
    
    def delete_task(self, task_id: int) -> None:
        cursor = self.conn.cursor()
        cursor.execute('''
            DELETE FROM tasks where id = ?
        ''', (task_id,))
        self.conn.commit()

    def update_task(self, task_id: int, new_title: str, new_description: str) -> None:
        cursor = self.conn.cursor()
        cursor.execute('''
            UPDATE tasks 
            SET title = ?, description = ?
            WHERE id = ?
        ''', (new_title, new_description, task_id))
        self.conn.commit()

    def update_task_status(self, task_id: int, completed: bool) -> None:
        cursor = self.conn.cursor()
        cursor.execute('''
            UPDATE tasks
            SET completed = ?
            WHERE id = ?
        ''', (completed, task_id))
        self.conn.commit()

    def get_all_tasks(self) -> list[Task]:
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM tasks
        ''')
        all_tasks = []
        for task in cursor.fetchall():
            all_tasks.append(self.row_to_task(task))
        return all_tasks

    def search_tasks_by_title(self, title: str) -> list[Task]:
        r_title = title.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_')
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM tasks
            WHERE LOWER(title) LIKE LOWER(?) ESCAPE '\\'
        ''', (f"%{r_title}%",))
        search = cursor.fetchall()
        results = []
        for task in search:
            results.append(self.row_to_task(task))
        return results

    def get_tasks_by_status(self, completed: bool) -> list[Task]:
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM tasks
            WHERE completed = ?
        ''', (completed,))
        search = cursor.fetchall()
        results = []
        for task in search:
            results.append(self.row_to_task(task))
        return results

    def get_tasks_sorted_by_title(self) -> list[Task]:
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM tasks
            ORDER BY title ASC
        ''')
        search = cursor.fetchall()
        results = []
        for task in search:
            results.append(self.row_to_task(task))
        return results

    def get_tasks_page(self, limit: int, offset: int) -> list[Task]:
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM tasks
            ORDER BY id ASC
            LIMIT ? OFFSET ?
        ''', (limit, offset))
        search = cursor.fetchall()
        results = []
        for task in search:
            results.append(self.row_to_task(task))
        return results

    def get_tasks_count(self) -> int:
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT COUNT(*) FROM tasks
        ''')
        return cursor.fetchone()[0]