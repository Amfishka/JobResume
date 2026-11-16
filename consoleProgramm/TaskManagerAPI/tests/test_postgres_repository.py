from task_manager.postgres_repository import PostgresTaskRepository as ptr
from task_manager.task import Task
import tests.constants_for_fake as cnst
from task_manager.database import SessionLocal
from sqlalchemy import text
import pytest

@pytest.fixture
async def repository():
    async with SessionLocal() as session:
        repository = ptr(session)

        await session.execute(
            text("TRUNCATE TABLE tasks RESTART IDENTITY")
        )
        await session.commit()

        yield repository

async def test_add_task(repository):
    task1 = Task(cnst.name_task, cnst.description_task)
    await repository.add_task(task1)
    task = await repository.get_task_by_id(task1.id)
    assert task1.id is not None
    assert task is not None
    assert task.title == task1.title
    assert task.description == task1.description


async def test_get_task_by_id(repository):
    task1 = Task(cnst.name_task, cnst.description_task)
    await repository.add_task(task1)
    task = await repository.get_task_by_id(task1.id)
    assert task is not None
    assert task1.id == task.id
    assert task1.title == task.title
    assert task1.description == task.description
    assert task1.completed == task.completed


async def test_get_task_by_id_not_found(repository):
    task1 = Task(cnst.name_task, cnst.description_task)
    await repository.add_task(task1)
    task = await repository.get_task_by_id(999)
    assert task is None


async def test_update_task_status(repository):
    task1 = Task(cnst.name_task, cnst.description_task)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    await repository.add_task(task1)
    await repository.add_task(task2)
    await repository.update_task_status(task1.id, True)
    await repository.update_task_status(task2.id, False)
    updated_task1 = await repository.get_task_by_id(task1.id)
    updated_task2 = await repository.get_task_by_id(task2.id)
    assert updated_task1 is not None
    assert updated_task2 is not None
    assert updated_task1.completed is True
    assert updated_task2.completed is False


async def test_update_task_status_not_found(repository):
    task1 = Task(cnst.name_task, cnst.description_task)
    await repository.add_task(task1)
    await repository.update_task_status(999, True)
    assert await repository.get_tasks_count() == 1
    assert (await repository.get_task_by_id(task1.id)).completed is False

async def test_delete_task(repository):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, False)
    await repository.add_task(task1)
    await repository.add_task(task2)
    await repository.delete_task(task1.id)
    result = await repository.get_all_tasks()
    assert len(result) == 1
    assert result[0].title == task2.title
    assert await repository.get_task_by_id(task1.id) is None


async def test_delete_task_not_found(repository):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    await repository.add_task(task1)
    await repository.delete_task(999)
    result = await repository.get_all_tasks()
    assert len(result) == 1
    assert result[0].title == task1.title

async def test_update_task(repository):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    await repository.add_task(task1)
    await repository.update_task(task1.id, cnst.name_task2, cnst.description_task)
    result = await repository.get_task_by_id(task1.id)
    assert result.id == task1.id
    assert result.completed == task1.completed
    assert result.title == cnst.name_task2
    assert result.description == cnst.description_task

async def test_update_task_not_found(repository):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    await repository.add_task(task1)
    await repository.update_task(999, cnst.name_fake, cnst.description_task)
    result = await repository.get_all_tasks()
    assert len(result) == 1
    assert result[0].title == task1.title
    assert result[0].description == task1.description

async def test_get_tasks_count(repository):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    assert await repository.get_tasks_count() == 0
    await repository.add_task(task1)
    await repository.add_task(task2)
    assert await repository.get_tasks_count() == 2

async def test_get_all_tasks(repository):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    await repository.add_task(task1)
    await repository.add_task(task2)
    results = await repository.get_all_tasks()
    assert len(results) == 2
    assert results[0].title == task1.title
    assert results[1].title == task2.title
    assert results[0].description == task1.description
    assert results[0].completed == task1.completed
    assert results[1].description == task2.description
    assert results[1].completed == task2.completed

async def test_search_tasks_by_title(repository):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    await repository.add_task(task1)
    await repository.add_task(task2)
    result = await repository.search_tasks_by_title(task1.title)
    assert len(result) == 1
    assert result[0].title == task1.title

async def test_search_tasks_by_title_partial(repository):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    await repository.add_task(task1)
    await repository.add_task(task2)
    search_title = task1.title[5:]
    result = await repository.search_tasks_by_title(search_title)
    assert len(result) == 1
    assert result[0].title == task1.title

async def test_search_tasks_by_title_partial_with_special_symbol(repository):
    task1 = Task(cnst.name_special, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    await repository.add_task(task1)
    await repository.add_task(task2)
    result = await repository.search_tasks_by_title("%")
    assert len(result) == 1
    assert result[0].title == task1.title
    result = await repository.search_tasks_by_title("_")
    assert len(result) == 1
    assert result[0].title == task1.title
    result = await repository.search_tasks_by_title("\\")
    assert len(result) == 1
    assert result[0].title == task1.title
    result = await repository.search_tasks_by_title("fastapi")
    assert len(result) == 1
    assert result[0].title == task2.title

async def test_search_tasks_by_title_partial_with_random_case(repository):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    await repository.add_task(task1)
    await repository.add_task(task2)
    result = await repository.search_tasks_by_title("fASTapi")
    assert len(result) == 1
    assert result[0].title == task2.title
    result = await repository.search_tasks_by_title("изучить")
    assert len(result) == 2
    assert {task.title for task in result} == {
        task1.title,
        task2.title
    }

async def test_search_tasks_by_title_not_found(repository):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    await repository.add_task(task1)
    result = await repository.search_tasks_by_title(cnst.name_fake)
    assert len(result) == 0

async def test_get_tasks_by_status_completed(repository):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    await repository.add_task(task1)
    await repository.add_task(task2)
    result = await repository.get_tasks_by_status(True)
    assert len(result) == 1
    assert result[0].title == task2.title
    assert result[0].completed is True

async def test_get_tasks_by_status_uncompleted(repository):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    await repository.add_task(task1)
    await repository.add_task(task2)
    result = await repository.get_tasks_by_status(False)
    assert len(result) == 1
    assert result[0].title == task1.title
    assert result[0].completed is False

async def test_get_tasks_by_status_not_found(repository):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    await repository.add_task(task1)
    result = await repository.get_tasks_by_status(True)
    assert len(result) == 0

async def test_get_tasks_sorted_by_title(repository):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    task3 = Task(cnst.name_task3, cnst.description_task3, True)
    await repository.add_task(task1)
    await repository.add_task(task2)
    await repository.add_task(task3)
    results = await repository.get_tasks_sorted_by_title()
    assert len(results) == 3
    assert results[0].title == task3.title
    assert results[1].title == task2.title
    assert results[2].title == task1.title

async def test_get_tasks_page(repository):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    task3 = Task(cnst.name_task3, cnst.description_task3, True)
    await repository.add_task(task1)
    await repository.add_task(task2)
    await repository.add_task(task3)
    first_page = await repository.get_tasks_page(2, 0)
    assert len(first_page) == 2
    assert first_page[0].title == task1.title
    assert first_page[1].title == task2.title
    second_page = await repository.get_tasks_page(2, 2)
    assert len(second_page) == 1
    assert second_page[0].title == task3.title
