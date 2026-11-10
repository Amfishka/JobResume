from typing import Any, Optional
from .task import Task
from .task_repository import TaskRepository
import psycopg

class PostgresTaskRepository(TaskRepository):

    def __init__(self,
                host: str="localhost",
                port: int=5432,
                dbname: str="task_manager",
                user: str="task_user",
                password: str="") -> None:
        self.host=host
        self.port=port
        self.dbname=dbname
        self.user=user
        self.password=password
        self.conn = psycopg.connect(
            host=self.host,
            port=self.port,
            dbname=self.dbname,
            user=self.user,
            password=self.password
        )

    def initialize_database(self) -> None:
            self.create_table()

    def create_table(self) -> None:
        with self.conn.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id SERIAL PRIMARY KEY,
                    title TEXT NOT NULL,
                    description TEXT,
                    completed BOOLEAN NOT NULL DEFAULT FALSE
                )
            """)
        self.conn.commit()

    def close_connection(self) -> None:
        self.conn.close()

    def row_to_task(self, row: tuple[Any, ...]) -> Task:
            return Task(
                row[1],
                row[2],
                row[3],
                id = row[0]
            )

    def get_task_by_id(self, task_id: int) -> Optional[Task]:
        with self.conn.cursor() as cursor:
            cursor.execute("""
                SELECT * FROM tasks
                WHERE id = %s
            """, (task_id,)
            )
            result = cursor.fetchone()
            if result is not None:
                return self.row_to_task(result)
            else:
                return None

    def add_task(self, task: Task) -> None:
        with self.conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO tasks(title, description, completed)
                VALUES (%s, %s, %s)
                RETURNING id
            """, (task.title, task.description, task.completed)
            )
            result = cursor.fetchone()
            if result is not None:
                task.id = result[0]
        self.conn.commit()

    def delete_task(self, task_id: int) -> None:
        with self.conn.cursor() as cursor:
            cursor.execute("""
                DELETE FROM tasks WHERE id = %s
            """, (task_id,)
            )
        self.conn.commit()

    def update_task(self, task_id: int, new_title: str, new_description: str) -> None:
        with self.conn.cursor() as cursor:
            cursor.execute("""
                UPDATE tasks
                SET title = %s, description = %s
                WHERE id = %s
            """, (new_title, new_description, task_id,)
            )
        self.conn.commit()

    def update_task_status(self, task_id: int, completed: bool) -> None:
        with self.conn.cursor() as cursor:
            cursor.execute("""
                UPDATE tasks
                SET completed = %s
                WHERE id = %s
            """, (completed, task_id,)
            )
        self.conn.commit()

    def get_all_tasks(self) -> list[Task]:
        with self.conn.cursor() as cursor:
            cursor.execute("""
                SELECT * FROM tasks
                """
            )
            all_tasks = []
            for task in cursor.fetchall():
                all_tasks.append(self.row_to_task(task))
            return all_tasks

    def search_tasks_by_title(self, title: str) -> list[Task]:
        r_title = title.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_')
        with self.conn.cursor() as cursor:
            cursor.execute('''
                SELECT * FROM tasks
                WHERE title ILIKE %s ESCAPE '\\'
            ''', (f"%{r_title}%",))
            search = cursor.fetchall()
            results = []
            for task in search:
                results.append(self.row_to_task(task))
            return results

    def get_tasks_by_status(self, completed: bool) -> list[Task]:
        with self.conn.cursor() as cursor:
            cursor.execute("""
                SELECT * FROM tasks
                WHERE completed = %s
                """, (completed,)
            )
            all_tasks = []
            for task in cursor.fetchall():
                all_tasks.append(self.row_to_task(task))
            return all_tasks

    def get_tasks_sorted_by_title(self) -> list[Task]:
        with self.conn.cursor() as cursor:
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
        with self.conn.cursor() as cursor:
            cursor.execute('''
                SELECT * FROM tasks
                ORDER BY id ASC
                LIMIT %s OFFSET %s
            ''', (limit, offset))
            search = cursor.fetchall()
            results = []
            for task in search:
                results.append(self.row_to_task(task))
            return results

    def get_tasks_count(self) -> int:
        with self.conn.cursor() as cursor:
            cursor.execute('''
                SELECT COUNT(*) FROM tasks
            ''')
            result = cursor.fetchone()
            if result is None:
                return 0
            return result[0]