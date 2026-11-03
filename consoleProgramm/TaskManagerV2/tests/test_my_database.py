import task_manager.my_database as db
from task_manager.task import Task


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
task1 = Task(name_task, description_task)
task2 = Task(name_task2, description_task2, True)
task3 = Task(name_task3, description_task3, False)
task4 = Task(name_task4, description_task4)
task5 = Task(name_task5, description_task5, True)
task6 = Task(name_task6, description_task6, False)
task_Wrong = Task(name_task, description_task, id=999)
task_empty = Task("", "")
task_with_space = Task(f" {name_task}  ", description_task)

def get_id_by_title(cursor, title):
    cursor.execute('''
        SELECT id FROM tasks
        WHERE title = ?
    ''', (title,))
    return cursor.fetchone()[0]

def test_add_task(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")

    conn = db.create_connection()
    db.create_table(conn)

    try:
        db.add_task(conn, task1)

        tasks = db.get_all_tasks(conn)

        assert len(tasks) == 1
        assert tasks[0].title == name_task
        assert tasks[0].description == description_task
        assert tasks[0].id is not None

    finally:
        conn.close()

def test_delete_task(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
    
    conn = db.create_connection()
    db.create_table(conn)

    try:
        db.add_task(conn, task1)
        cursor = conn.cursor()
        id_deleted = get_id_by_title(cursor, name_task)
        db.delete_task(conn, id_deleted)
        tasks = db.get_all_tasks(conn)
        assert len(tasks) == 0
    finally:
        conn.close()

def test_delete_task_for_many_row(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
    
    conn = db.create_connection()
    db.create_table(conn)

    try:
        db.add_task(conn, task1)
        db.add_task(conn, task2)
        db.add_task(conn, task3)
        cursor = conn.cursor()
        id_deleted = get_id_by_title(cursor, name_task)
        db.delete_task(conn, id_deleted)
        tasks = db.get_all_tasks(conn)
        assert len(tasks) == 2
        assert tasks[0].title == task2.title
        assert tasks[1].title == task3.title
    finally:
        conn.close()

def test_update_task(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
             
    conn = db.create_connection()
    db.create_table(conn)

    try:
        db.add_task(conn, task1)
        cursor = conn.cursor()
        update_id = get_id_by_title(cursor, name_task)
        db.update_task(conn, update_id, name_task2, description_task2)
        task = db.get_task_by_id(conn, update_id)
        assert task.title == name_task2
        assert task.description == description_task2
    finally:
        conn.close()

def test_get_task_by_id_not_found(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                  
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        assert db.get_task_by_id(conn, 999) is None
    finally:
        conn.close()

def test_get_task_by_id(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                  
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        db.add_task(conn, task1)
        cursor = conn.cursor()
        id_task = get_id_by_title(cursor, name_task)
        check_task = db.get_task_by_id(conn, id_task)
        assert check_task is not None
        assert check_task.title == name_task
        assert check_task.description == description_task
        assert check_task.id == id_task
    finally:
        conn.close()

def test_update_task_status(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                  
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        db.add_task(conn, task1)
        cursor = conn.cursor()
        id_task = get_id_by_title(cursor, task1.title)
        db.update_task_status(conn, id_task, True)
        assert db.get_task_by_id(conn, id_task).completed is True
    finally:
        conn.close()

def test_update_task_status_to_false(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                  
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        db.add_task(conn, task2)
        cursor = conn.cursor()
        id_task = get_id_by_title(cursor, task2.title)
        db.update_task_status(conn, id_task, False)
        assert db.get_task_by_id(conn, id_task).completed is False
    finally:
        conn.close()

def test_delete_task_not_found(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                  
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        db.delete_task(conn, 999)
        assert db.get_all_tasks(conn) == []
    finally:
        conn.close()

def test_update_task_not_found(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                  
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        db.update_task(conn, 999, name_task, description_task)
        assert db.get_all_tasks(conn) == []
    finally:
        conn.close()

def test_search_tasks_by_title(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                      
    conn = db.create_connection()
    db.create_table(conn)

    try:
        db.add_task(conn, task1)
        result = db.search_tasks_by_title(conn, task1.title)
        assert len(result) == 1
        assert result[0].title == task1.title
    finally:
        conn.close()

def test_search_tasks_by_title_not_found(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                      
    conn = db.create_connection()
    db.create_table(conn)

    try:
        db.add_task(conn, task1)
        result = db.search_tasks_by_title(conn, task2.title)
        assert len(result) == 0
    finally:
        conn.close()

def test_search_tasks_by_title_partial_match(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                      
    conn = db.create_connection()
    db.create_table(conn)

    try:
        db.add_task(conn, task1)
        search_text = task1.title[7: ] #Должно быть Python
        result = db.search_tasks_by_title(conn, search_text)
        assert len(result) == 1
        assert search_text in result[0].title 
    finally:
        conn.close()

def test_get_tasks_by_status_completed(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                      
    conn = db.create_connection()
    db.create_table(conn)

    try:
        db.add_task(conn, task1)
        db.add_task(conn, task2)
        results = db.get_tasks_by_status(conn, True)
        assert len(results) == 1
        assert results[0].completed is True
        assert results[0].title == task2.title
    finally:
        conn.close()

def test_get_tasks_by_status_not_completed(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                      
    conn = db.create_connection()
    db.create_table(conn)

    try:
        db.add_task(conn, task1)
        db.add_task(conn, task2)
        results = db.get_tasks_by_status(conn, False)
        assert len(results) == 1
        assert results[0].completed is False
        assert results[0].title == task1.title
    finally:
        conn.close()

def test_get_tasks_count(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                      
    conn = db.create_connection()
    db.create_table(conn)

    try:
        assert db.get_tasks_count(conn) == 0
        db.add_task(conn, task1)
        db.add_task(conn, task2)
        assert db.get_tasks_count(conn) == 2

    finally:
        conn.close()    

def test_get_tasks_sorted_by_title(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                      
    conn = db.create_connection()
    db.create_table(conn)

    try:
        db.add_task(conn, task1)
        db.add_task(conn, task2)
        results = db.get_tasks_sorted_by_title(conn)
        assert len(results) == 2
        assert results[0].title == task2.title
        assert results[1].title == task1.title
    finally:
        conn.close() 

def test_get_tasks_page(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                      
    conn = db.create_connection()
    db.create_table(conn)

    try:
        db.add_task(conn, task1)
        db.add_task(conn, task2)
        db.add_task(conn, task3)
        first_page = db.get_tasks_page(conn, 2, 0)
        assert len(first_page) == 2
        assert first_page[0].title == task1.title
        assert first_page[1].title == task2.title
        second_page = db.get_tasks_page(conn, 2, 2)
        assert len(second_page) == 1
        assert second_page[0].title == task3.title
    finally:
        conn.close() 