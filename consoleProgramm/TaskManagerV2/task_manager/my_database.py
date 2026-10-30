import sqlite3
from .task import Task

DB_NAME = "tasks.db"

def initialize_database():
    connect = create_connection()
    try:
        create_table(connect)
    finally:
        connect.close()

def create_connection():
    conn = sqlite3.connect(DB_NAME)
    return conn

def create_table(conn):
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            completed INTEGER NOT NULL DEFAULT 0
        );
    ''')
    conn.commit()

def add_task(conn, task):
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO tasks (title, description, completed)
        VALUES (?, ?, ?);
    ''', (task.title, task.description, task.completed))
    task.id = cursor.lastrowid
    conn.commit()
    

def get_all_tasks(conn):
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM tasks
    ''')
    all_tasks = []
    for task in cursor.fetchall():
        all_tasks.append(Task(task[1], task[2], bool(task[3]), id=task[0]))
    return all_tasks

def get_task_by_id(conn, id):
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM tasks
        WHERE id = ?
    ''', (id,))
    result = cursor.fetchone()
    if result is not None:
        return Task(result[1], result[2], bool(result[3]), id=result[0])
    else:
        return None 

def search_tasks_by_title(conn, title):
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM tasks
        WHERE title LIKE ?
    ''', (f"%{title}%",))
    search = cursor.fetchall()
    results = []
    for task in search:
        results.append(Task(task[1], task[2], bool(task[3]), id=task[0]))
    return results

def delete_task(conn, id):
    cursor = conn.cursor()
    cursor.execute('''
        DELETE FROM tasks where id = ?
    ''', (id,))
    conn.commit()

def update_task(conn, id, new_title, new_description):
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE tasks 
        SET title = ?, description = ?
        WHERE id = ?
    ''', (new_title, new_description, id))
    conn.commit()

def update_task_status(conn, id, completed):
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE tasks
        SET completed = ?
        WHERE id = ?
    ''', (completed, id))
    conn.commit()

def get_tasks_by_status(conn, completed):
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM tasks
        WHERE completed = ?
    ''', (completed,))
    search = cursor.fetchall()
    results = []
    for task in search:
        results.append(Task(task[1], task[2], bool(task[3]), id=task[0]))
    return results

def get_tasks_count(conn):
    cursor = conn.cursor()
    cursor.execute('''
        SELECT COUNT(*) FROM tasks
    ''')
    return cursor.fetchone()[0]

def get_tasks_sorted_by_title(conn):
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM tasks
        ORDER BY title ASC
    ''')
    search = cursor.fetchall()
    results = []
    for task in search:
        results.append(Task(task[1], task[2], bool(task[3]), id=task[0]))
    return results

def get_tasks_page(conn, limit, offset):
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM tasks
        ORDER BY id ASC
        LIMIT ? OFFSET ?
    ''', (limit, offset))
    search = cursor.fetchall()
    results = []
    for task in search:
        results.append(Task(task[1], task[2], bool(task[3]), id=task[0]))
    return results
