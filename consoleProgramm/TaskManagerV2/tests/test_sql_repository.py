import constants_for_fake as cnst
from task_manager.task import Task
from task_manager.task_service import TaskService  
import pytest
from task_manager.sqlite_repository import SQLiteTaskRepository

name_fake_db = "test_bd.db"

def create_connect(tmp_path):
    repository = SQLiteTaskRepository(f"{tmp_path}/{name_fake_db}")
    ts = TaskService(repository)
    print(repository.db_name)
    repository.create_table()
    return (repository, ts)

def test_complete_task(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task)
    repository, ts = create_connect(tmp_path)
    try:
        ts.add_task(task1)
        task = repository.get_task_by_id(task1.id)
        ts.complete_task(task.id)
        updated_task = repository.get_task_by_id(task1.id)
        assert updated_task.completed is True         
    finally:
        repository.close_connection()

def test_complete_task_not_found(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task)
    repository, ts = create_connect(tmp_path)
    try:
        ts.add_task(task1)
        with pytest.raises(ValueError):
            ts.complete_task(999)
        assert ts.get_tasks_count() == 1
        assert bool(repository.get_task_by_id(task1.id).completed) is False         
        
    finally:
        repository.close_connection()

def test_uncomplete_task(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, True)
    repository, ts = create_connect(tmp_path)
    try:
        ts.add_task(task1)
        ts.uncomplete_task(task1.id)
        assert bool(repository.get_task_by_id(task1.id).completed) is False         
    finally:
        repository.close_connection()

def test_uncomplete_task_not_found(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, True)
    repository, ts = create_connect(tmp_path)
    try:
        ts.add_task(task1)
        with pytest.raises(ValueError):
            ts.uncomplete_task(999)
        assert ts.get_tasks_count() == 1
        assert bool(repository.get_task_by_id(task1.id).completed) is True         
    finally:
        repository.close_connection()

def test_complete_task_already_completed(tmp_path, monkeypatch):
    task1 = Task(cnst.name_task, cnst.description_task, True)
    calls = 0
    def fake_update_task_status(self, task_id, completed):
        nonlocal calls
        calls += 1
    monkeypatch.setattr(SQLiteTaskRepository, "update_task_status", fake_update_task_status)    
    repository, ts = create_connect(tmp_path)              
    try:
        ts.add_task(task1)
        with pytest.raises(ValueError):
            ts.complete_task(task1.id)
        assert repository.get_task_by_id(task1.id).completed is True 
        assert calls == 0       
    finally:
        repository.close_connection()

def test_uncomplete_task_already_uncompleted(tmp_path, monkeypatch):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    calls = 0
    def fake_update_task_status(self, task_id, completed):
        nonlocal calls
        calls += 1
    monkeypatch.setattr(SQLiteTaskRepository, "update_task_status", fake_update_task_status)         
    repository, ts = create_connect(tmp_path)  
    try:
        ts.add_task(task1)
        with pytest.raises(ValueError):
            ts.uncomplete_task(task1.id)
        assert repository.get_task_by_id(task1.id).completed is False
        assert calls == 0    
    finally:
        repository.close_connection()

def test_delete_task(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, False)   
    repository, ts = create_connect(tmp_path)  
    try:
        ts.add_task(task1)
        ts.add_task(task2)
        ts.delete_task(task1.id)
        result = ts.get_all_tasks()
        assert len(result) == 1
        assert result[0].title == task2.title
        assert repository.get_task_by_id(task1.id) is None
    finally:
        repository.close_connection()

def test_delete_task_not_found(tmp_path, monkeypatch):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    calls = 0
    def fake_delete_task(self, task_id):
        nonlocal calls
        calls += 1
    monkeypatch.setattr(SQLiteTaskRepository, "delete_task", fake_delete_task)                  
    repository, ts = create_connect(tmp_path)  
    try:
        ts.add_task(task1)
        with pytest.raises(ValueError):
           ts.delete_task(999)
        assert calls == 0
        result = ts.get_all_tasks()
        assert len(result) == 1
        assert result[0].title == task1.title
    finally:
        repository.close_connection()

def test_edit_task(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    repository, ts = create_connect(tmp_path)  
    try:
        ts.add_task(task1)
        ts.edit_task(task1.id, cnst.name_task2, cnst.description_task)
        result = repository.get_task_by_id(task1.id)
        assert result.title == cnst.name_task2       
        assert result.description == cnst.description_task
    finally:
        repository.close_connection()

def test_edit_task_not_found(tmp_path, monkeypatch):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    calls = 0
    def fake_update_task(self, task_id, new_title, new_description):
        nonlocal calls
        calls += 1
    monkeypatch.setattr(SQLiteTaskRepository, "update_task", fake_update_task)            
    repository, ts = create_connect(tmp_path)  
    try:
        ts.add_task(task1)
        with pytest.raises(ValueError):
            ts.edit_task(999, cnst.name_fake, cnst.description_task)
        assert calls == 0
        result = ts.get_all_tasks()
        assert len(result) == 1
        assert result[0].title == task1.title
        assert result[0].description == task1.description
    finally:
        repository.close_connection()
 
def test_edit_task_empty_title(tmp_path, monkeypatch):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    calls = 0
    def fake_update_task(self, task_id, new_title, new_description):
        nonlocal calls
        calls += 1
    monkeypatch.setattr(SQLiteTaskRepository, "update_task", fake_update_task)                
    repository, ts = create_connect(tmp_path)  
    try:
        ts.add_task(task1)
        with pytest.raises(ValueError):
            ts.edit_task(task1.id, cnst.name_empty, cnst.description_task)
        assert calls == 0
        result = repository.get_task_by_id(task1.id)
        assert result.title == task1.title
        assert result.description == task1.description
    finally:
        repository.close_connection()

def test_edit_task_strips_title(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, False)        
    repository, ts = create_connect(tmp_path)
    try:
        ts.add_task(task1)
        ts.edit_task(task1.id, f"  {task1.title}  ", task1.description)
        result = repository.get_task_by_id(task1.id)
        assert result.title == task1.title
        assert result.description == task1.description
    finally:
        repository.close_connection()

def test_add_task_empty_title(tmp_path, monkeypatch):
    task_empty = Task(cnst.name_empty, cnst.description_task, False)        
    repository, ts = create_connect(tmp_path)
    try:
        with pytest.raises(ValueError):
            ts.add_task(task_empty)
        assert ts.get_tasks_count() == 0
    finally:
        repository.close_connection()

def test_add_task_strips_title(tmp_path, monkeypatch):
    task_with_space = Task(cnst.name_with_space, cnst.description_task, False)        
    repository, ts = create_connect(tmp_path)
    try:
        ts.add_task(task_with_space)
        task = repository.get_task_by_id(task_with_space.id) 
        assert task is not None
        assert task.title == task_with_space.title
    finally:
        repository.close_connection()

def test_edit_task_no_changes(tmp_path, monkeypatch):
    task1 = Task(cnst.name_task, cnst.description_task, False)        
    repository, ts = create_connect(tmp_path)
    calls = 0
    def fake_update_task(self, task_id, new_title, new_description):
        nonlocal calls
        calls += 1
    monkeypatch.setattr(SQLiteTaskRepository, "update_task", fake_update_task)   
    try:
        ts.add_task(task1)
        ts.edit_task(task1.id, task1.title, task1.description)
        assert calls == 0
    finally:
        repository.close_connection()

def test_edit_task_with_changes(tmp_path, monkeypatch):
    task1 = Task(cnst.name_task, cnst.description_task, False)        
    repository, ts = create_connect(tmp_path)
    calls = 0
    def fake_update_task(self, task_id, new_title, new_description):
        nonlocal calls
        calls += 1
    monkeypatch.setattr(SQLiteTaskRepository, "update_task", fake_update_task)   
    try:
        ts.add_task(task1)
        ts.edit_task(task1.id, cnst.name_task2, task1.description)
        assert calls == 1
    finally:
        repository.close_connection()

def test_edit_task_description_changed(tmp_path, monkeypatch):
    task1 = Task(cnst.name_task, cnst.description_task, False)        
    repository, ts = create_connect(tmp_path)
    calls = 0
    def fake_update_task(self, task_id, new_title, new_description):
        nonlocal calls
        calls += 1
    monkeypatch.setattr(SQLiteTaskRepository, "update_task", fake_update_task)   
    
    try:
        ts.add_task(task1)
        ts.edit_task(task1.id, task1.title, cnst.description_task2)
        assert calls == 1
    finally:
        repository.close_connection()

def test_get_tasks_count(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, False)  
    task2 = Task(cnst.name_task2, cnst.description_task2, True) 
    repository, ts = create_connect(tmp_path)
    try:
        assert ts.get_tasks_count() == 0
        ts.add_task(task1)
        ts.add_task(task2)
        assert ts.get_tasks_count() == 2
    finally:
        repository.close_connection()

def test_get_all_tasks(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, False)  
    task2 = Task(cnst.name_task2, cnst.description_task2, True) 
    repository, ts = create_connect(tmp_path)
    try:
        assert len(ts.get_all_tasks()) == 0
        ts.add_task(task1)
        ts.add_task(task2)
        results = ts.get_all_tasks()
        assert len(results) == 2
        assert results[0].title == task1.title
        assert results[1].title == task2.title
    finally:
        repository.close_connection()

def test_search_tasks_by_title(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, False)  
    task2 = Task(cnst.name_task2, cnst.description_task2, True) 
    repository, ts = create_connect(tmp_path)
    try:
        ts.add_task(task1)
        ts.add_task(task2)
        result = ts.search_tasks_by_title(task1.title)
        assert len(result) == 1
        assert result[0].title == task1.title
    finally:
        repository.close_connection()

def test_search_tasks_by_title_partial(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, False)  
    task2 = Task(cnst.name_task2, cnst.description_task2, True) 
    repository, ts = create_connect(tmp_path)
    try:
        ts.add_task(task1)
        ts.add_task(task2)
        search_title = task1.title[5:]
        result = ts.search_tasks_by_title(search_title)
        assert len(result) == 1
        assert result[0].title == task1.title
    finally:
        repository.close_connection()

def test_search_tasks_by_title_partial_with_special_symbol(tmp_path):
    task1 = Task(cnst.name_special, cnst.description_task, False)  
    task2 = Task(cnst.name_task2, cnst.description_task2, True) 
    repository, ts = create_connect(tmp_path)
    try:
        ts.add_task(task1)
        ts.add_task(task2)
        result = ts.search_tasks_by_title("%")
        assert len(result) == 1
        assert result[0].title == task1.title
        result = ts.search_tasks_by_title("_")
        assert len(result) == 1
        assert result[0].title == task1.title
        result = ts.search_tasks_by_title("\\")
        assert len(result) == 1
        assert result[0].title == task1.title
        result = ts.search_tasks_by_title("fastapi")
        assert len(result) == 1
        assert result[0].title == task2.title
    finally:
        repository.close_connection()

def test_search_tasks_by_title_partial_with_random_case(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, False)  
    task2 = Task(cnst.name_task2, cnst.description_task2, True) 
    repository, ts = create_connect(tmp_path)
    try:
        ts.add_task(task1)
        ts.add_task(task2)
        result = ts.search_tasks_by_title("fASTapi")
        assert len(result) == 1
        assert result[0].title == task2.title
        result = ts.search_tasks_by_title("изучить")
        assert len(result) == 2
        assert result[0].title == task1.title
    finally:
        repository.close_connection()

def test_search_tasks_by_title_not_found(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, False)  
    repository, ts = create_connect(tmp_path)
    try:
        ts.add_task(task1)
        result = ts.search_tasks_by_title(cnst.name_fake)
        assert len(result) == 0
    finally:
        repository.close_connection()

def test_get_tasks_by_status_completed(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, False)  
    task2 = Task(cnst.name_task2, cnst.description_task2, True) 
    repository, ts = create_connect(tmp_path)
    
    try:
        ts.add_task(task1)
        ts.add_task(task2)
        result = ts.get_tasks_by_status(True)
        assert len(result) == 1
        assert result[0].title == task2.title
        assert result[0].completed is True
    finally:
        repository.close_connection()

def test_get_tasks_by_status_uncompleted(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, False)  
    task2 = Task(cnst.name_task2, cnst.description_task2, True) 
    repository, ts = create_connect(tmp_path)
    try:
        ts.add_task(task1)
        ts.add_task(task2)

        result = ts.get_tasks_by_status(False)
        assert len(result) == 1
        assert result[0].title == task1.title
        assert result[0].completed is False
        
    finally:
        repository.close_connection()

def test_get_tasks_by_status_not_found(tmp_path, monkeypatch):
    task1 = Task(cnst.name_task, cnst.description_task, False)  
    repository, ts = create_connect(tmp_path)
    try:
        ts.add_task(task1)
        result = ts.get_tasks_by_status(True)
        assert len(result) == 0
        
    finally:
        repository.close_connection()

def test_get_tasks_sorted_by_title(tmp_path, monkeypatch):
    task1 = Task(cnst.name_task, cnst.description_task, False)  
    task2 = Task(cnst.name_task2, cnst.description_task2, True) 
    task3 = Task(cnst.name_task3, cnst.description_task3, True) 
    repository, ts = create_connect(tmp_path)

    try:
        ts.add_task(task1)
        ts.add_task(task2)
        ts.add_task(task3)
        results = ts.get_tasks_sorted_by_title()
        assert len(results) == 3
        assert results[0].title == task3.title
        assert results[1].title == task2.title
        assert results[2].title == task1.title
    finally:
        repository.close_connection() 

def test_get_tasks_page(tmp_path, monkeypatch):
    task1 = Task(cnst.name_task, cnst.description_task, False)  
    task2 = Task(cnst.name_task2, cnst.description_task2, True) 
    task3 = Task(cnst.name_task3, cnst.description_task3, True) 
    repository, ts = create_connect(tmp_path)
    try:
        ts.add_task(task1)
        ts.add_task(task2)
        ts.add_task(task3)
        first_page = ts.get_tasks_page(2, 0)
        assert len(first_page) == 2
        assert first_page[0].title == task1.title
        assert first_page[1].title == task2.title
        second_page = ts.get_tasks_page(2, 2)
        assert len(second_page) == 1
        assert second_page[0].title == task3.title
    finally:
        repository.close_connection() 