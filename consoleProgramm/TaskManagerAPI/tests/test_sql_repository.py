import tests.constants_for_fake as cnst
from task_manager.task import Task
from task_manager.sqlite_repository import SQLiteTaskRepository

name_fake_db = "test_bd.db"

def create_connect(tmp_path):
    repository = SQLiteTaskRepository(f"{tmp_path}/{name_fake_db}")
    print(repository.db_name)
    repository.create_table()
    return repository

def test_complete_task(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task)
    repository = create_connect(tmp_path)
    try:
        repository.add_task(task1)
        task = repository.get_task_by_id(task1.id)
        repository.update_task_status(task.id, True)
        updated_task = repository.get_task_by_id(task1.id)
        assert updated_task.completed is True
    finally:
        repository.close_connection()

def test_complete_task_not_found(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task)
    repository = create_connect(tmp_path)
    try:
        repository.add_task(task1)
        repository.update_task_status(999, True)
        assert repository.get_tasks_count() == 1
        assert bool(repository.get_task_by_id(task1.id).completed) is False

    finally:
        repository.close_connection()

def test_uncomplete_task(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, True)
    repository = create_connect(tmp_path)
    try:
        repository.add_task(task1)
        repository.update_task_status(task1.id, False)
        assert bool(repository.get_task_by_id(task1.id).completed) is False
    finally:
        repository.close_connection()

def test_uncomplete_task_not_found(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, True)
    repository = create_connect(tmp_path)
    try:
        repository.add_task(task1)
        repository.update_task_status(999, False)
        assert repository.get_tasks_count() == 1
        assert bool(repository.get_task_by_id(task1.id).completed) is True
    finally:
        repository.close_connection()

def test_delete_task(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, False)
    repository = create_connect(tmp_path)
    try:
        repository.add_task(task1)
        repository.add_task(task2)
        repository.delete_task(task1.id)
        result = repository.get_all_tasks()
        assert len(result) == 1
        assert result[0].title == task2.title
        assert repository.get_task_by_id(task1.id) is None
    finally:
        repository.close_connection()

def test_delete_task_not_found(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    repository = create_connect(tmp_path)
    try:
        repository.add_task(task1)
        repository.delete_task(999)
        result = repository.get_all_tasks()
        assert len(result) == 1
        assert result[0].title == task1.title
    finally:
        repository.close_connection()

def test_update_task(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    repository = create_connect(tmp_path)
    try:
        repository.add_task(task1)
        repository.update_task(task1.id, cnst.name_task2, cnst.description_task)
        result = repository.get_task_by_id(task1.id)
        assert result.title == cnst.name_task2
        assert result.description == cnst.description_task
    finally:
        repository.close_connection()

def test_update_task_not_found(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    repository = create_connect(tmp_path)
    try:
        repository.add_task(task1)
        repository.update_task(999, cnst.name_fake, cnst.description_task)
        result = repository.get_all_tasks()
        assert len(result) == 1
        assert result[0].title == task1.title
        assert result[0].description == task1.description
    finally:
        repository.close_connection()

def test_get_tasks_count(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    repository = create_connect(tmp_path)
    try:
        assert repository.get_tasks_count() == 0
        repository.add_task(task1)
        repository.add_task(task2)
        assert repository.get_tasks_count() == 2
    finally:
        repository.close_connection()

def test_get_all_tasks(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    repository = create_connect(tmp_path)
    try:
        assert len(repository.get_all_tasks()) == 0
        repository.add_task(task1)
        repository.add_task(task2)
        results = repository.get_all_tasks()
        assert len(results) == 2
        assert results[0].title == task1.title
        assert results[1].title == task2.title
    finally:
        repository.close_connection()

def test_search_tasks_by_title(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    repository = create_connect(tmp_path)
    try:
        repository.add_task(task1)
        repository.add_task(task2)
        result = repository.search_tasks_by_title(task1.title)
        assert len(result) == 1
        assert result[0].title == task1.title
    finally:
        repository.close_connection()

def test_search_tasks_by_title_partial(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    repository = create_connect(tmp_path)
    try:
        repository.add_task(task1)
        repository.add_task(task2)
        search_title = task1.title[5:]
        result = repository.search_tasks_by_title(search_title)
        assert len(result) == 1
        assert result[0].title == task1.title
    finally:
        repository.close_connection()

def test_search_tasks_by_title_partial_with_special_symbol(tmp_path):
    task1 = Task(cnst.name_special, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    repository = create_connect(tmp_path)
    try:
        repository.add_task(task1)
        repository.add_task(task2)
        result = repository.search_tasks_by_title("%")
        assert len(result) == 1
        assert result[0].title == task1.title
        result = repository.search_tasks_by_title("_")
        assert len(result) == 1
        assert result[0].title == task1.title
        result = repository.search_tasks_by_title("\\")
        assert len(result) == 1
        assert result[0].title == task1.title
        result = repository.search_tasks_by_title("fastapi")
        assert len(result) == 1
        assert result[0].title == task2.title
    finally:
        repository.close_connection()

def test_search_tasks_by_title_partial_with_random_case(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    repository = create_connect(tmp_path)
    try:
        repository.add_task(task1)
        repository.add_task(task2)
        result = repository.search_tasks_by_title("fASTapi")
        assert len(result) == 1
        assert result[0].title == task2.title
        result = repository.search_tasks_by_title("изучить")
        assert len(result) == 2
        assert result[0].title == task1.title
    finally:
        repository.close_connection()

def test_search_tasks_by_title_not_found(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    repository = create_connect(tmp_path)
    try:
        repository.add_task(task1)
        result = repository.search_tasks_by_title(cnst.name_fake)
        assert len(result) == 0
    finally:
        repository.close_connection()

def test_get_tasks_by_status_completed(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    repository = create_connect(tmp_path)

    try:
        repository.add_task(task1)
        repository.add_task(task2)
        result = repository.get_tasks_by_status(True)
        assert len(result) == 1
        assert result[0].title == task2.title
        assert result[0].completed is True
    finally:
        repository.close_connection()

def test_get_tasks_by_status_uncompleted(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    repository = create_connect(tmp_path)
    try:
        repository.add_task(task1)
        repository.add_task(task2)

        result = repository.get_tasks_by_status(False)
        assert len(result) == 1
        assert result[0].title == task1.title
        assert result[0].completed is False

    finally:
        repository.close_connection()

def test_get_tasks_by_status_not_found(tmp_path, monkeypatch):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    repository = create_connect(tmp_path)
    try:
        repository.add_task(task1)
        result = repository.get_tasks_by_status(True)
        assert len(result) == 0

    finally:
        repository.close_connection()

def test_get_tasks_sorted_by_title(tmp_path, monkeypatch):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    task3 = Task(cnst.name_task3, cnst.description_task3, True)
    repository = create_connect(tmp_path)

    try:
        repository.add_task(task1)
        repository.add_task(task2)
        repository.add_task(task3)
        results = repository.get_tasks_sorted_by_title()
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
    repository = create_connect(tmp_path)
    try:
        repository.add_task(task1)
        repository.add_task(task2)
        repository.add_task(task3)
        first_page = repository.get_tasks_page(2, 0)
        assert len(first_page) == 2
        assert first_page[0].title == task1.title
        assert first_page[1].title == task2.title
        second_page = repository.get_tasks_page(2, 2)
        assert len(second_page) == 1
        assert second_page[0].title == task3.title
    finally:
        repository.close_connection()