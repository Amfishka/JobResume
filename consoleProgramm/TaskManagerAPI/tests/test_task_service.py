import pytest
from task_manager.task_service import TaskService
from task_manager.task import Task
import tests.constants_for_fake as cnst
from tests.constants_for_fake import FakeRepository
from my_exception.task_exception import (
    TaskNotFoundError,
    TaskEmptyTitleError,
    TaskAlreadyCompletedError,
    TaskAlreadyUnCompletedError,
)

def fake_connect(list_tasks : list[Task] | None = None ) -> tuple[FakeRepository, TaskService]:
    repository = FakeRepository(list_tasks)
    ts = TaskService(repository)
    return (repository, ts)

async def test_complete_task():
    task1 = Task(cnst.name_task, cnst.description_task)
    repository, ts = fake_connect([task1])
    await ts.complete_task(task1.id)
    assert (await repository.get_task_by_id(task1.id)).completed is True

async def test_complete_task_not_found():
    task1 = Task(cnst.name_task, cnst.description_task)
    repository, ts = fake_connect([task1])
    with pytest.raises(TaskNotFoundError):
        await ts.complete_task(999)
    assert await ts.get_tasks_count() == 1
    assert (await repository.get_task_by_id(task1.id)).completed is False

async def test_uncomplete_task():
    task1 = Task(cnst.name_task, cnst.description_task, True)
    repository, ts = fake_connect([task1])
    await ts.uncomplete_task(task1.id)
    assert (await repository.get_task_by_id(task1.id)).completed is False

async def test_uncomplete_task_not_found():
    task1 = Task(cnst.name_task, cnst.description_task, True)
    repository, ts = fake_connect([task1])
    with pytest.raises(TaskNotFoundError):
        await ts.uncomplete_task(999)
    assert await ts.get_tasks_count() == 1
    assert (await repository.get_task_by_id(task1.id)).completed is True

async def test_complete_task_already_completed(monkeypatch):
    task1 = Task(cnst.name_task, cnst.description_task, True)
    repository, ts = fake_connect([task1])
    calls = 0
    async def fake_update_task_status(self, task_id, completed):
        nonlocal calls
        calls += 1
    monkeypatch.setattr(FakeRepository, "update_task_status", fake_update_task_status)
    with pytest.raises(TaskAlreadyCompletedError):
        await ts.complete_task(task1.id)
    assert (await repository.get_task_by_id(task1.id)).completed is True
    assert calls == 0

async def test_uncomplete_task_already_uncompleted(monkeypatch):
    task1 = Task(cnst.name_task, cnst.description_task)
    repository, ts = fake_connect([task1])
    calls = 0
    async def fake_update_task_status(self, task_id, completed):
        nonlocal calls
        calls += 1
    monkeypatch.setattr(FakeRepository, "update_task_status", fake_update_task_status)
    with pytest.raises(TaskAlreadyUnCompletedError):
        await ts.uncomplete_task(task1.id)
    assert (await repository.get_task_by_id(task1.id)).completed is False
    assert calls == 0

async def test_delete_task():
    task1 = Task(cnst.name_task, cnst.description_task, True)
    task2 = Task(cnst.name_task2, cnst.description_task2)
    repository, ts = fake_connect([task1, task2])
    await ts.delete_task(task1.id)
    result = await ts.get_all_tasks()
    assert len(result) == 1
    assert result[0].title == task2.title
    assert await repository.get_task_by_id(task1.id) is None

async def test_delete_task_not_found(monkeypatch):
    task1 = Task(cnst.name_task, cnst.description_task, True)
    repository, ts = fake_connect([task1])
    calls = 0
    async def fake_delete_task(self, task_id):
        nonlocal calls
        calls += 1
    monkeypatch.setattr(FakeRepository, "delete_task", fake_delete_task)
    with pytest.raises(TaskNotFoundError):
        await ts.delete_task(999)
    assert calls == 0
    result = await ts.get_all_tasks()
    assert len(result) == 1
    assert result[0].title == task1.title

async def test_update_task():
    task1 = Task(cnst.name_task, cnst.description_task, True)
    repository, ts = fake_connect([task1])
    await ts.update_task(task1.id, cnst.name_task2, cnst.description_task2)
    result = await repository.get_task_by_id(task1.id)
    assert result is not None
    assert result.title == cnst.name_task2
    assert result.description == cnst.description_task2

async def test_update_task_not_found(monkeypatch):
    task1 = Task(cnst.name_task, cnst.description_task, True)
    repository, ts = fake_connect([task1])
    calls = 0
    async def fake_update_task(self, task_id, new_title, new_description):
        nonlocal calls
        calls += 1
    monkeypatch.setattr(FakeRepository, "update_task", fake_update_task)
    with pytest.raises(TaskNotFoundError):
        await ts.update_task(999, cnst.name_fake, cnst.description_empty)
    assert calls == 0
    result = await ts.get_all_tasks()
    assert len(result) == 1
    assert result[0].title == task1.title
    assert result[0].description == task1.description

async def test_update_task_empty_title(monkeypatch):
    task1 = Task(cnst.name_task, cnst.description_task, True)
    repository, ts = fake_connect([task1])
    calls = 0
    async def fake_update_task(self, task_id, new_title, new_description):
        nonlocal calls
        calls += 1
    monkeypatch.setattr(FakeRepository, "update_task", fake_update_task)
    with pytest.raises(TaskEmptyTitleError):
        await ts.update_task(task1.id, cnst.name_empty, cnst.description_task3)
    assert calls == 0
    result = await repository.get_task_by_id(task1.id)
    assert result is not None
    assert result.title == task1.title
    assert result.description == task1.description

async def test_update_task_strips_title():
    task1 = Task(cnst.name_task, cnst.description_task, True)
    repository, ts = fake_connect([task1])
    await ts.update_task(task1.id, f"  {task1.title}  ", task1.description)
    result = await repository.get_task_by_id(task1.id)
    assert result is not None
    assert result.title == task1.title
    assert result.description == task1.description

async def test_add_task_strips_title():
    task_with_space = Task(cnst.name_with_space, cnst.description_task)
    repository, ts = fake_connect([task_with_space])
    await ts.add_task(task_with_space)
    task = await repository.get_task_by_id(task_with_space.id)
    assert task is not None
    assert task.title == task_with_space.title

async def test_add_task_empty_title(monkeypatch):
    task_empty_title = Task(cnst.name_empty, cnst.description_task)
    repository, ts = fake_connect([task_empty_title])
    calls = 0
    async def fake_db_add_task(self, task):
        nonlocal calls
        calls += 1
    monkeypatch.setattr(FakeRepository, "add_task", fake_db_add_task)
    with pytest.raises(TaskEmptyTitleError):
        await ts.add_task(task_empty_title)
    assert calls == 0

async def test_update_task_no_changes(monkeypatch):
    task1 = Task(cnst.name_task, cnst.description_task, True)
    repository, ts = fake_connect([task1])
    calls = 0
    async def fake_update_task(self, task_id, new_title, new_description):
        nonlocal calls
        calls += 1
    monkeypatch.setattr(FakeRepository, "update_task", fake_update_task)
    await ts.update_task(task1.id, task1.title, task1.description)
    assert calls == 0


async def test_update_task_with_changes(monkeypatch):
    task1 = Task(cnst.name_task, cnst.description_task, True)
    repository, ts = fake_connect([task1])
    calls = 0
    async def fake_update_task(self, task_id, new_title, new_description):
        nonlocal calls
        calls += 1
    monkeypatch.setattr(FakeRepository, "update_task", fake_update_task)
    await ts.update_task(task1.id, cnst.name_task2, task1.description)
    assert calls == 1


async def test_update_task_description_changed(monkeypatch):
    task1 = Task(cnst.name_task, cnst.description_task, True)
    repository, ts = fake_connect([task1])
    calls = 0
    async def fake_update_task(self, task_id, new_title, new_description):
        nonlocal calls
        calls += 1
    monkeypatch.setattr(FakeRepository, "update_task", fake_update_task)
    await ts.update_task(task1.id, task1.title, cnst.description_task2)
    assert calls == 1

async def test_get_tasks_count():
    task1 = Task(cnst.name_task, cnst.description_task, True)
    task2 = Task(cnst.name_task, cnst.description_task, True)
    repository, ts = fake_connect()
    assert await ts.get_tasks_count() == 0
    await ts.add_task(task1)
    await ts.add_task(task2)
    assert await ts.get_tasks_count() == 2

async def test_get_all_tasks():
    task1 = Task(cnst.name_task, cnst.description_task, True)
    task2 = Task(cnst.name_task, cnst.description_task, True)
    repository, ts = fake_connect()
    assert len(await ts.get_all_tasks()) == 0
    await ts.add_task(task1)
    await ts.add_task(task2)
    results = await ts.get_all_tasks()
    assert len(results) == 2
    assert results[0].title == task1.title
    assert results[1].title == task2.title

async def test_search_tasks_by_title():
    task1 = Task(cnst.name_task, cnst.description_task, True)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    repository, ts = fake_connect([task1, task2])
    result = await ts.search_tasks_by_title(task1.title)
    assert len(result) == 1
    assert result[0].title == task1.title
    result2 = await ts.search_tasks_by_title(task2.title)
    assert len(result2) == 1
    assert result2[0].title == task2.title

async def test_search_tasks_by_title_partial():
    task1 = Task(cnst.name_task, cnst.description_task, True)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    repository, ts = fake_connect([task1, task2])
    search_title = task1.title[5:]
    result = await ts.search_tasks_by_title(search_title)
    assert len(result) == 1
    assert result[0].title == task1.title

async def test_search_tasks_by_title_partial_with_special_symbol(tmp_path):
    task1 = Task(cnst.name_special, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    repository, ts = fake_connect([task1, task2])
    result = await ts.search_tasks_by_title("%")
    assert len(result) == 1
    assert result[0].title == task1.title
    result = await ts.search_tasks_by_title("_")
    assert len(result) == 1
    assert result[0].title == task1.title
    result = await ts.search_tasks_by_title("\\")
    assert len(result) == 1
    assert result[0].title == task1.title

async def test_search_tasks_by_title_partial_with_random_case(tmp_path):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    repository, ts = fake_connect([task1, task2])
    result = await ts.search_tasks_by_title("fASTapi")
    assert len(result) == 1
    assert result[0].title == task2.title
    result = await ts.search_tasks_by_title("изучить")
    assert len(result) == 2
    assert result[0].title == task1.title

async def test_search_tasks_by_title_not_found():
    task1 = Task(cnst.name_task, cnst.description_task, True)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    repository, ts = fake_connect([task1, task2])
    result = await ts.search_tasks_by_title(cnst.name_fake)
    assert len(result) == 0

async def test_get_tasks_by_status_completed():
    task1 = Task(cnst.name_task, cnst.description_task, True)
    task2 = Task(cnst.name_task2, cnst.description_task2, False)
    repository, ts = fake_connect([task1, task2])
    result = await ts.get_tasks_by_status(True)
    assert len(result) == 1
    assert result[0].title == task1.title
    assert result[0].completed is True

async def test_get_tasks_by_status_uncompleted():
    task1 = Task(cnst.name_task, cnst.description_task, True)
    task2 = Task(cnst.name_task2, cnst.description_task2, False)
    repository, ts = fake_connect([task1, task2])
    result = await ts.get_tasks_by_status(False)
    assert len(result) == 1
    assert result[0].title == task2.title
    assert result[0].completed is False

async def test_get_tasks_by_status_not_found():
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, False)
    repository, ts = fake_connect([task1, task2])
    result = await ts.get_tasks_by_status(True)
    assert len(result) == 0

async def test_get_tasks_sorted_by_title():
    task1 = Task(cnst.name_task, cnst.description_task, True)
    task2 = Task(cnst.name_task2, cnst.description_task2, False)
    task3 = Task(cnst.name_task3, cnst.description_task3)
    repository, ts = fake_connect([task1, task2, task3])
    results = await ts.get_tasks_sorted_by_title()
    assert len(results) == 3
    assert results[0].title == task3.title
    assert results[1].title == task2.title
    assert results[2].title == task1.title

async def test_get_tasks_page():
    task1 = Task(cnst.name_task, cnst.description_task, True)
    task2 = Task(cnst.name_task2, cnst.description_task2, False)
    task3 = Task(cnst.name_task3, cnst.description_task3)
    repository, ts = fake_connect([task1, task2, task3])
    first_page = await ts.get_tasks_page(2, 0)
    assert len(first_page) == 2
    assert first_page[0].title == task1.title
    assert first_page[1].title == task2.title
    second_page = await ts.get_tasks_page(2, 2)
    assert len(second_page) == 1
    assert second_page[0].title == task3.title
