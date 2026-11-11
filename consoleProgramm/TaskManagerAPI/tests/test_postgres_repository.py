from task_manager.postgres_repository import PostgresTaskRepository as ptr
from task_manager.task import Task
import tests.constants_for_fake as cnst
import os

def create_test_conn() -> ptr:
    repository = ptr(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", "5432")),
            dbname=os.getenv("DB_NAME", "task_manager"),
            user=os.getenv("DB_USER", "task_user"),
            password=os.getenv("DB_PASSWORD", "")
    )
    repository.create_table()
    cleare_test_table(repository)
    return repository

def cleare_test_table(repository: ptr) -> None:
    with repository.conn.cursor() as cursor:
        cursor.execute(
            "TRUNCATE TABLE tasks RESTART IDENTITY;"
        )

def test_add_task():
    repository = create_test_conn()
    task1 = Task(cnst.name_task, cnst.description_task)
    try:
        repository.add_task(task1)
        task = repository.get_task_by_id(task1.id)
        assert task1.id is not None
        assert task is not None
        assert task.title == task1.title
        assert task.description == task1.description
    finally:
        repository.close_connection()

def test_get_task_by_id():
    repository = create_test_conn()
    task1 = Task(cnst.name_task, cnst.description_task)
    try:
        repository.add_task(task1)
        task = repository.get_task_by_id(task1.id)
        assert task is not None
        assert task1.id == task.id
        assert task1.title == task.title
        assert task1.description == task.description
        assert task1.completed == task.completed
    finally:
        repository.close_connection()

def test_get_task_by_id_not_found():
    repository = create_test_conn()
    task1 = Task(cnst.name_task, cnst.description_task)
    try:
        repository.add_task(task1)
        task = repository.get_task_by_id(999)
        assert task is None
    finally:
        repository.close_connection()

def test_update_task_status():
    task1 = Task(cnst.name_task, cnst.description_task)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    repository = create_test_conn()
    try:
        repository.add_task(task1)
        repository.add_task(task2)
        repository.update_task_status(task1.id, True)
        repository.update_task_status(task2.id, False)
        updated_task1 = repository.get_task_by_id(task1.id)
        updated_task2 = repository.get_task_by_id(task2.id)
        assert updated_task1 is not None
        assert updated_task2 is not None
        assert updated_task1.completed is True
        assert updated_task2.completed is False
    finally:
        repository.close_connection()

def test_update_task_status_not_found():
    task1 = Task(cnst.name_task, cnst.description_task)
    repository = create_test_conn()
    try:
        repository.add_task(task1)
        repository.update_task_status(999, True)
        assert repository.get_tasks_count() == 1
        assert repository.get_task_by_id(task1.id).completed is False

    finally:
        repository.close_connection()

def test_delete_task():
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, False)
    repository = create_test_conn()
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

def test_delete_task_not_found():
    task1 = Task(cnst.name_task, cnst.description_task, False)
    repository = create_test_conn()
    try:
        repository.add_task(task1)
        repository.delete_task(999)
        result = repository.get_all_tasks()
        assert len(result) == 1
        assert result[0].title == task1.title
    finally:
        repository.close_connection()

def test_update_task():
    task1 = Task(cnst.name_task, cnst.description_task, False)
    repository = create_test_conn()
    try:
        repository.add_task(task1)
        repository.update_task(task1.id, cnst.name_task2, cnst.description_task)
        result = repository.get_task_by_id(task1.id)
        assert result.id == task1.id
        assert result.completed == task1.completed
        assert result.title == cnst.name_task2
        assert result.description == cnst.description_task
    finally:
        repository.close_connection()

def test_update_task_not_found():
    task1 = Task(cnst.name_task, cnst.description_task, False)
    repository = create_test_conn()
    try:
        repository.add_task(task1)
        repository.update_task(999, cnst.name_fake, cnst.description_task)
        result = repository.get_all_tasks()
        assert len(result) == 1
        assert result[0].title == task1.title
        assert result[0].description == task1.description
    finally:
        repository.close_connection()

def test_get_tasks_count():
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    repository = create_test_conn()
    try:
        assert repository.get_tasks_count() == 0
        repository.add_task(task1)
        repository.add_task(task2)
        assert repository.get_tasks_count() == 2
    finally:
        repository.close_connection()

def test_get_all_tasks():
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    repository = create_test_conn()
    try:
        repository.add_task(task1)
        repository.add_task(task2)
        results = repository.get_all_tasks()
        assert len(results) == 2
        assert results[0].title == task1.title
        assert results[1].title == task2.title
        assert results[0].description == task1.description
        assert results[0].completed == task1.completed
        assert results[1].description == task2.description
        assert results[1].completed == task2.completed
    finally:
        repository.close_connection()

def test_search_tasks_by_title():
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    repository = create_test_conn()
    try:
        repository.add_task(task1)
        repository.add_task(task2)
        result = repository.search_tasks_by_title(task1.title)
        assert len(result) == 1
        assert result[0].title == task1.title
    finally:
        repository.close_connection()

def test_search_tasks_by_title_partial():
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    repository = create_test_conn()
    try:
        repository.add_task(task1)
        repository.add_task(task2)
        search_title = task1.title[5:]
        result = repository.search_tasks_by_title(search_title)
        assert len(result) == 1
        assert result[0].title == task1.title
    finally:
        repository.close_connection()

def test_search_tasks_by_title_partial_with_special_symbol():
    task1 = Task(cnst.name_special, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    repository = create_test_conn()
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

def test_search_tasks_by_title_partial_with_random_case():
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    repository = create_test_conn()
    try:
        repository.add_task(task1)
        repository.add_task(task2)
        result = repository.search_tasks_by_title("fASTapi")
        assert len(result) == 1
        assert result[0].title == task2.title
        result = repository.search_tasks_by_title("изучить")
        assert len(result) == 2
        assert {task.title for task in result} == {
            task1.title,
            task2.title
        }
    finally:
        repository.close_connection()

def test_search_tasks_by_title_not_found():
    task1 = Task(cnst.name_task, cnst.description_task, False)
    repository = create_test_conn()
    try:
        repository.add_task(task1)
        result = repository.search_tasks_by_title(cnst.name_fake)
        assert len(result) == 0
    finally:
        repository.close_connection()

def test_get_tasks_by_status_completed():
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    repository = create_test_conn()

    try:
        repository.add_task(task1)
        repository.add_task(task2)
        result = repository.get_tasks_by_status(True)
        assert len(result) == 1
        assert result[0].title == task2.title
        assert result[0].completed is True
    finally:
        repository.close_connection()

def test_get_tasks_by_status_uncompleted():
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    repository = create_test_conn()
    try:
        repository.add_task(task1)
        repository.add_task(task2)

        result = repository.get_tasks_by_status(False)
        assert len(result) == 1
        assert result[0].title == task1.title
        assert result[0].completed is False

    finally:
        repository.close_connection()

def test_get_tasks_by_status_not_found():
    task1 = Task(cnst.name_task, cnst.description_task, False)
    repository = create_test_conn()
    try:
        repository.add_task(task1)
        result = repository.get_tasks_by_status(True)
        assert len(result) == 0

    finally:
        repository.close_connection()

def test_get_tasks_sorted_by_title():
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    task3 = Task(cnst.name_task3, cnst.description_task3, True)
    repository  = create_test_conn()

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

def test_get_tasks_page():
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    task3 = Task(cnst.name_task3, cnst.description_task3, True)
    repository = create_test_conn()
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