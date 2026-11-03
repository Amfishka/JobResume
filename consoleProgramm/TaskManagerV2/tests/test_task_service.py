import pytest
from task_manager import my_database as db
from task_manager.task_service import TaskService as ts
from .test_my_database import task1, task2, task3, task_empty, task_with_space
from task_manager.sqlite_repository import SQLiteTaskRepository

sqllite_repository = SQLiteTaskRepository(db.initialize_database())

main_repository = sqllite_repository

def test_complete_task(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
    conn = db.create_connection()
    db.create_table(conn)
    try:
        db.add_task(conn, task1)
        task = db.get_task_by_id(conn, task1.id)
        ts.complete_task(conn, task.id)
        updated_task = db.get_task_by_id(conn, task1.id)
        assert updated_task.completed is True         
        
    finally:
        conn.close()

def test_complete_task_not_found(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                  
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        db.add_task(conn, task1)
        with pytest.raises(ValueError):
            ts.complete_task(conn, 999)
        assert db.get_tasks_count(conn) == 1
        assert bool(db.get_task_by_id(conn, task1.id).completed) is False         
        
    finally:
        conn.close()

def test_uncomplete_task(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
    conn = db.create_connection()
    db.create_table(conn)
    try:
        db.add_task(conn, task2)
        task = db.get_task_by_id(conn, task2.id)
        ts.uncomplete_task(conn, task.id)
        updated_task = db.get_task_by_id(conn, task2.id)
        assert updated_task.completed is False         
        
    finally:
        conn.close()

def test_uncomplete_task_not_found(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                  
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        db.add_task(conn, task2)
        with pytest.raises(ValueError):
            ts.uncomplete_task(conn, 999)
        assert db.get_tasks_count(conn) == 1
        assert bool(db.get_task_by_id(conn, task2.id).completed) is True         
        
    finally:
        conn.close()

def test_complete_task_already_completed(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
    calls = 0
    def fake_update_task_status(conn, task_id, completed):
        nonlocal calls
        calls += 1
    monkeypatch.setattr(db, "update_task_status", fake_update_task_status)                     
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        db.add_task(conn, task2)
        task = db.get_task_by_id(conn, task2.id)
        with pytest.raises(ValueError):
            ts.complete_task(conn, task.id)
        updated_task = db.get_task_by_id(conn, task2.id)
        assert updated_task.completed is True 
        assert calls == 0       
        
    finally:
        conn.close()


def test_uncomplete_task_already_uncompleted(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
    calls = 0
    def fake_update_task_status(conn, task_id, completed):
        nonlocal calls
        calls += 1
    monkeypatch.setattr(db, "update_task_status", fake_update_task_status)         
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        db.add_task(conn, task1)
        task = db.get_task_by_id(conn, task1.id)
        with pytest.raises(ValueError):
            ts.uncomplete_task(conn, task.id)
        updated_task = db.get_task_by_id(conn, task1.id)
        assert updated_task.completed is False
        assert calls == 0    
        
    finally:
        conn.close()

def test_delete_task(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                  
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        db.add_task(conn, task1)
        db.add_task(conn, task2)
        ts.delete_task(conn, task1.id)
        result = db.get_all_tasks(conn)
        assert len(result) == 1
        assert result[0].title == task2.title
        assert db.get_task_by_id(conn, task1.id) is None
    finally:
        conn.close()

def test_delete_task_not_found(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
    calls = 0
    def fake_delete_task(conn, task_id):
        nonlocal calls
        calls += 1
    monkeypatch.setattr(db, "delete_task", fake_delete_task)                  
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        db.add_task(conn, task1)
        with pytest.raises(ValueError):
           ts.delete_task(conn, 999)
        assert calls == 0
        result = db.get_all_tasks(conn)
        assert len(result) == 1
        assert result[0].title == task1.title
    finally:
        conn.close()

def test_edit_task(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                  
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        db.add_task(conn, task1)
        ts.edit_task(conn, task1.id, task2.title, task2.description)
        result = db.get_task_by_id(conn, task1.id)
        assert result.title == task2.title        
        assert result.description == task2.description
    finally:
        conn.close()

def test_edit_task_not_found(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")  
    calls = 0
    def fake_update_task(conn, id, new_title, new_description):
        nonlocal calls
        calls += 1
    monkeypatch.setattr(db, "update_task", fake_update_task)            
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        db.add_task(conn, task1)
        with pytest.raises(ValueError):
            ts.edit_task(conn, 999, "title", "description")
        assert calls == 0
        result = db.get_all_tasks(conn)
        assert len(result) == 1
        assert result[0].title == task1.title
        assert result[0].description == task1.description
    finally:
        conn.close()
 
def test_edit_task_empty_title(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
    calls = 0
    def fake_update_task(conn, id, new_title, new_description):
        nonlocal calls
        calls += 1
    monkeypatch.setattr(db, "update_task", fake_update_task)                
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        db.add_task(conn, task1)
        with pytest.raises(ValueError):
            ts.edit_task(conn, task1.id, " ", "description")
        assert calls == 0
        result = db.get_task_by_id(conn, task1.id)
        assert result.title == task1.title
        assert result.description == task1.description
    finally:
        conn.close()

def test_edit_task_strips_title(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                  
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        db.add_task(conn, task1)
        ts.edit_task(conn, task1.id, f"  {task1.title}  ", task1.description)
        result = db.get_task_by_id(conn, task1.id)
        assert result.title == task1.title
        assert result.description == task1.description
    finally:
        conn.close()

def test_add_task_empty_title(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                  
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        ts.add_task(conn, task_empty)
        assert db.get_tasks_count(conn) == 0
    finally:
        conn.close()

def test_add_task_strips_title(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                  
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        ts.add_task(conn, task_with_space)
        task = db.get_task_by_id(conn, task_with_space.id) 
        assert task is not None
        assert task.title == task_with_space.title
    finally:
        conn.close()

def test_add_task_empty_title(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
    calls = 0
    def fake_db_add_task(conn, task):
        nonlocal calls
        calls += 1 
    conn = db.create_connection()
    db.create_table(conn)
    monkeypatch.setattr(db, "add_task", fake_db_add_task)
    try:
        with pytest.raises(ValueError):
            ts.add_task(conn, task_empty)
        assert calls == 0
        
    finally:
        conn.close()

def test_edit_task_no_changes(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                  
    conn = db.create_connection()
    db.create_table(conn)
    calls = 0
    def fake_update_task(conn, id, new_title, new_description):
        nonlocal calls
        calls += 1
    monkeypatch.setattr(db, "update_task", fake_update_task)   
    
    try:
        ts.add_task(conn, task1)
        ts.edit_task(conn, task1.id, task1.title, task1.description)
        assert calls == 0
    finally:
        conn.close()

def test_edit_task_with_changes(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                  
    conn = db.create_connection()
    db.create_table(conn)
    calls = 0
    def fake_update_task(conn, id, new_title, new_description):
        nonlocal calls
        calls += 1
    monkeypatch.setattr(db, "update_task", fake_update_task)   
    
    try:
        ts.add_task(conn, task1)
        ts.edit_task(conn, task1.id, task2.title, task1.description)
        assert calls == 1
    finally:
        conn.close()

def test_edit_task_description_changed(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                  
    conn = db.create_connection()
    db.create_table(conn)
    calls = 0
    def fake_update_task(conn, id, new_title, new_description):
        nonlocal calls
        calls += 1
    monkeypatch.setattr(db, "update_task", fake_update_task)   
    
    try:
        ts.add_task(conn, task1)
        ts.edit_task(conn, task1.id, task1.title, task2.description)
        assert calls == 1
    finally:
        conn.close()

def test_get_tasks_count(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                  
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        assert ts.get_tasks_count(conn) == 0
        ts.add_task(conn, task1)
        ts.add_task(conn, task2)
        assert ts.get_tasks_count(conn) == 2
    finally:
        conn.close()

def test_get_all_tasks(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                  
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        assert len(ts.get_all_tasks(conn)) == 0
        ts.add_task(conn, task1)
        ts.add_task(conn, task2)
        results = ts.get_all_tasks(conn)
        assert len(results) == 2
        assert results[0].title == task1.title
        assert results[1].title == task2.title

    finally:
        conn.close()

def test_search_tasks_by_title(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                  
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        ts.add_task(conn, task1)
        result = ts.search_tasks_by_title(conn, task1.title)
        assert len(result) == 1
        assert result[0].title == task1.title
    finally:
        conn.close()


def test_search_tasks_by_title_partial(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                  
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        ts.add_task(conn, task1)
        search_title = task1.title[0:5]
        result = ts.search_tasks_by_title(conn, search_title)
        assert len(result) == 1
        assert result[0].title == task1.title
    finally:
        conn.close()

def test_search_tasks_by_title_not_found(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                  
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        ts.add_task(conn, task1)
        result = ts.search_tasks_by_title(conn, "WrongTitle")
        assert len(result) == 0
    finally:
        conn.close()

def test_get_tasks_by_status_completed(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                  
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        ts.add_task(conn, task1)
        ts.add_task(conn, task2)

        result = ts.get_tasks_by_status(conn, True)
        assert len(result) == 1
        assert result[0].title == task2.title
        assert result[0].completed is True
        
    finally:
        conn.close()

def test_get_tasks_by_status_uncompleted(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                  
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        ts.add_task(conn, task1)
        ts.add_task(conn, task2)

        result = ts.get_tasks_by_status(conn, False)
        assert len(result) == 1
        assert result[0].title == task1.title
        assert result[0].completed is False
        
    finally:
        conn.close()

def test_get_tasks_by_status_not_found(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                  
    conn = db.create_connection()
    db.create_table(conn)
    
    try:
        ts.add_task(conn, task1)

        result = ts.get_tasks_by_status(conn, True)
        assert len(result) == 0
        
    finally:
        conn.close()

def test_get_tasks_sorted_by_title(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                      
    conn = db.create_connection()
    db.create_table(conn)

    try:
        ts.add_task(conn, task1)
        ts.add_task(conn, task2)
        ts.add_task(conn, task3)
        results = ts.get_tasks_sorted_by_title(conn)
        assert len(results) == 3
        assert results[0].title == task3.title
        assert results[1].title == task2.title
        assert results[2].title == task1.title
    finally:
        conn.close() 

def test_get_tasks_page(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
                      
    conn = db.create_connection()
    db.create_table(conn)

    try:
        ts.add_task(conn, task1)
        ts.add_task(conn, task2)
        ts.add_task(conn, task3)
        first_page = ts.get_tasks_page(conn, 2, 0)
        assert len(first_page) == 2
        assert first_page[0].title == task1.title
        assert first_page[1].title == task2.title
        second_page = ts.get_tasks_page(conn, 2, 2)
        assert len(second_page) == 1
        assert second_page[0].title == task3.title
    finally:
        conn.close() 