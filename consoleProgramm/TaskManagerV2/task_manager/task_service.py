import task_manager.my_database as db

def complete_task(conn, task_id):
    task = db.get_task_by_id(conn, task_id)
    if task is not None:
        if not task.completed:
            task.mark_completed()
            db.update_task_status(conn, task_id, task.completed)
        else:
            raise ValueError("Задача уже имеет статус выполненной")
    else:
        raise ValueError("Задача не найдена")

def uncomplete_task(conn, task_id):
    task = db.get_task_by_id(conn, task_id)
    if task is not None:
        if task.completed:
            task.mark_uncompleted()
            db.update_task_status(conn, task_id, task.completed)
        else:
            raise ValueError("Задача уже имеет статус невыполненной")
    else:
        raise ValueError("Задача не найдена")

def delete_task(conn, task_id):
    task = db.get_task_by_id(conn, task_id)
    if task is not None:
        db.delete_task(conn, task_id)
    else:
        raise ValueError("Задача не найдена")

def edit_task(conn, task_id, new_title, new_description):
    task = db.get_task_by_id(conn, task_id)
    if task is not None:
        new_title = new_title.strip()
        if new_title != "": 
            if (task.title != new_title or task.description != new_description):
                db.update_task(conn, task_id, new_title, new_description)
        else:
            raise ValueError("Название задачи не может быть пустым")
    else:
        raise ValueError("Задача не найдена")

def add_task(conn, task):
    task.title = task.title.strip()
    if task.title != "":
        db.add_task(conn, task)
    else:
        raise ValueError("Название задачи не может быть пустым")

def get_tasks_count(conn):
    return db.get_tasks_count(conn)

def get_all_tasks(conn):
    return db.get_all_tasks(conn)

def search_tasks_by_title(conn, title):
    return db.search_tasks_by_title(conn, title)

def get_tasks_by_status(conn, status):
    return db.get_tasks_by_status(conn, status)

def get_tasks_sorted_by_title(conn):
    return db.get_tasks_sorted_by_title(conn)

def get_tasks_page(conn, limit, offset):
    return db.get_tasks_page(conn, limit, offset)

