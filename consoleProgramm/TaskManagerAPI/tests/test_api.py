from fastapi.testclient import TestClient
from task_manager.api import app
from task_manager.dependencies import get_task_service
import pytest
from task_manager.task_service import TaskService
import tests.constants_for_fake  as cnst
from tests.constants_for_fake import FakeRepository
from task_manager.task import Task

# pages
p_tasks = "/tasks"
p_completed = "completed"
p_uncompleted = "uncompleted"
p_status = "status"
p_search = "search"
p_sorted = "sorted"
p_page = "page"
p_count = "count"
#params
pr_limit = "limit"
pr_offset = "offset"
# error
err_detail = "detail"
err_detail_not_found = "Task not found"
err_detail_already_completed = "task already completed"
err_detail_already_uncompleted = "task already uncompleted"
# name task rows
ntr_id = "id"
ntr_title = "title"
ntr_description = "description"
ntr_completed = "completed"

def tasks_to_json(task: Task):
    result_json = {
        ntr_id : task.id,
        ntr_title : task.title,
        ntr_description : task.description,
        ntr_completed : task.completed}
    return result_json

@pytest.fixture
def client():
    repository = FakeRepository()
    service = TaskService(repository)
    app.dependency_overrides[get_task_service] = lambda: service
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

def test_get_tasks(client):
    response = client.get(p_tasks)
    assert response.status_code == 200
    assert response.json() == []

def test_create_task(client):
    task1 = Task(cnst.name_task, cnst.description_task)
    response = client.post(
        p_tasks,
        json=tasks_to_json(task1)
    )
    assert response.status_code == 201
    task1.id = response.json()[ntr_id]
    data = response.json()
    assert data[ntr_id] == task1.id
    assert data[ntr_title] == task1.title
    assert data[ntr_description] == task1.description
    assert data[ntr_completed] is False

def test_create_task_empty_title(client):
    task1 = Task(cnst.name_empty, cnst.description_empty)
    response = client.post(
        p_tasks,
        json=tasks_to_json(task1)
    )
    assert response.status_code == 422
    assert client.get(f"{p_tasks}/{p_count}").json() == 0

def test_create_task_invalid_title_type(client):
    task1 = Task(123, cnst.description_empty)
    response = client.post(
        p_tasks,
        json=tasks_to_json(task1)
    )
    assert response.status_code == 422
    assert client.get(f"{p_tasks}/{p_count}").json() == 0

def test_create_task_invalid_description_type(client):
    task1 = Task(cnst.name_task, 123)
    response = client.post(
        p_tasks,
        json=tasks_to_json(task1)
    )
    assert response.status_code == 422
    assert client.get(f"{p_tasks}/{p_count}").json() == 0

def test_create_task_title_too_long(client):
    long_title = "a" * 201
    task1 = Task(long_title, cnst.description_task)
    response = client.post(
        url=f"{p_tasks}",
        json=tasks_to_json(task1)
    )
    assert response.status_code == 422

def test_create_task_description_too_long(client):
    long_description = "a" * 2001
    task1 = Task(cnst.name_task, long_description)
    response = client.post(
        url=f"{p_tasks}",
        json=tasks_to_json(task1)
    )
    assert response.status_code == 422
    assert client.get(f"{p_tasks}/{p_count}").json() == 0

def test_get_task_by_id(client):
    task1 = Task(cnst.name_task, cnst.description_task)
    response = client.post(
        p_tasks,
        json=tasks_to_json(task1)
    )
    assert response.status_code == 201
    task1.id = response.json()[ntr_id]
    result_task = client.get(f'{p_tasks}/{task1.id}')
    assert result_task.status_code == 200
    data = result_task.json()
    assert data[ntr_id] == task1.id
    assert data[ntr_title] == task1.title
    assert data[ntr_description] == task1.description
    assert data[ntr_completed] is False

def test_get_task_by_id_not_found(client):
    result_task = client.get(f'{p_tasks}/{999}')
    assert result_task.status_code == 404
    assert result_task.json()[err_detail] == err_detail_not_found

def test_delete_task(client):
    task1 = Task(cnst.name_task, cnst.description_task)
    task2 = Task(cnst.name_task2, cnst.description_task2)
    tasks = [task1, task2]
    for task in tasks:
        response = client.post(
            p_tasks,
            json=tasks_to_json(task)
        )
        assert response.status_code == 201
        task.id = response.json()[ntr_id]
    delete_task = client.delete(f"{p_tasks}/{task2.id}")
    assert delete_task.status_code == 204
    response_delete_task = client.get(f"{p_tasks}/{task2.id}")
    assert response_delete_task.status_code == 404
    response_all_tasks = client.get(p_tasks)
    assert response_all_tasks.status_code == 200
    data = response_all_tasks.json()
    assert len(data) == 1
    assert data[0][ntr_id] == task1.id

def test_delete_task_not_found(client):
    result_task = client.delete(f'{p_tasks}/{999}')
    assert result_task.status_code == 404
    assert result_task.json()[err_detail] == err_detail_not_found

def test_update_task(client):
    task1 = Task(cnst.name_task, cnst.description_task)
    response = client.post(
        p_tasks,
        json=tasks_to_json(task1)
    )
    assert response.status_code == 201
    task1.id = response.json()[ntr_id]
    update_task = client.put(
        f"{p_tasks}/{task1.id}",
        json={
            ntr_title : cnst.name_task2,
            ntr_description : cnst.description_task2
        }
    )
    assert update_task.status_code == 200
    check_response = client.get(f"{p_tasks}/{task1.id}")
    assert check_response.status_code == 200
    data = check_response.json()
    assert data[ntr_id] == task1.id
    assert data[ntr_title] == cnst.name_task2
    assert data[ntr_description] == cnst.description_task2
    assert data[ntr_completed] is False

def test_update_task_not_found(client):
    response = client.put(
        f"{p_tasks}/{999}",
        json={
            ntr_title : cnst.name_task2,
            ntr_description : cnst.description_task2
            }
        )
    assert response.status_code == 404
    assert response.json()[err_detail] == err_detail_not_found

def test_completed_task(client):
    task1 = Task(cnst.name_task, cnst.description_task)
    response = client.post(
        p_tasks,
        json=tasks_to_json(task1)
    )
    assert response.status_code == 201
    task1.id = response.json()[ntr_id]
    response_completed = client.patch(f"{p_tasks}/{task1.id}/{p_completed}")
    assert response_completed.status_code == 204
    response_check = client.get(f"{p_tasks}/{task1.id}")
    assert response_check.status_code == 200
    data = response_check.json()
    assert data[ntr_id] == task1.id
    assert data[ntr_completed] is True

def test_update_task_empty_title(client):
    task1 = Task(cnst.name_task, cnst.description_task)
    response = client.post(
        p_tasks,
        json=tasks_to_json(task1)
    )
    assert response.status_code == 201
    task1.id = response.json()[ntr_id]
    update_task = client.put(
        f"{p_tasks}/{task1.id}",
        json={
            ntr_title : cnst.name_empty,
            ntr_description : cnst.description_task2
        }
    )
    assert update_task.status_code == 422
    assert client.get(f"{p_tasks}/{task1.id}").json()[ntr_title] == task1.title

def test_update_task_title_too_long(client):
    task1 = Task(cnst.name_task, cnst.description_task)
    response = client.post(
        p_tasks,
        json=tasks_to_json(task1)
    )
    assert response.status_code == 201
    task1.id = response.json()[ntr_id]
    long_title = "a" * 201
    update_task = client.put(
        f"{p_tasks}/{task1.id}",
        json={
            ntr_title : long_title,
            ntr_description : cnst.description_task2
        }
    )
    assert update_task.status_code == 422
    assert client.get(f"{p_tasks}/{task1.id}").json()[ntr_title] == task1.title

def test_update_task_description_too_long(client):
    task1 = Task(cnst.name_task, cnst.description_task)
    response = client.post(
        p_tasks,
        json=tasks_to_json(task1)
    )
    assert response.status_code == 201
    task1.id = response.json()[ntr_id]
    long_description = "a" * 2001
    update_task = client.put(
        f"{p_tasks}/{task1.id}",
        json={
            ntr_title : cnst.name_task2,
            ntr_description : long_description
        }
    )
    assert update_task.status_code == 422
    assert client.get(f"{p_tasks}/{task1.id}").json()[ntr_description] == task1.description

def test_completed_task_already_complited(client):
    task1 = Task(cnst.name_task, cnst.description_task, True)
    response = client.post(
        p_tasks,
        json=tasks_to_json(task1)
    )
    assert response.status_code == 201
    task1.id = response.json()[ntr_id]
    response_completed = client.patch(f"{p_tasks}/{task1.id}/{p_completed}")
    assert response_completed.status_code == 400
    assert response_completed.json()[err_detail] == err_detail_already_completed

def test_completed_task_not_found(client):
    response = client.patch(f"{p_tasks}/{999}/{p_completed}")
    assert response.status_code == 404
    assert response.json()[err_detail] == err_detail_not_found

def test_uncompleted_task(client):
    task1 = Task(cnst.name_task, cnst.description_task, True)
    response = client.post(
        p_tasks,
        json=tasks_to_json(task1)
    )
    assert response.status_code == 201
    task1.id = response.json()[ntr_id]
    response_uncompleted = client.patch(f"{p_tasks}/{task1.id}/{p_uncompleted}")
    assert response_uncompleted.status_code == 204
    response_check = client.get(f"{p_tasks}/{task1.id}")
    assert response_check.status_code == 200
    data = response_check.json()
    assert data[ntr_id] == task1.id
    assert data[ntr_completed] is False

def test_uncompleted_task_already_uncomplited(client):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    response = client.post(
        p_tasks,
        json=tasks_to_json(task1)
    )
    assert response.status_code == 201
    task1.id = response.json()[ntr_id]
    response_uncompleted = client.patch(f"{p_tasks}/{task1.id}/{p_uncompleted}")
    assert response_uncompleted.status_code == 400
    assert response_uncompleted.json()[err_detail] == err_detail_already_uncompleted

def test_uncompleted_task_not_found(client):
    response = client.patch(f"{p_tasks}/{999}/{p_uncompleted}")
    assert response.status_code == 404
    assert response.json()[err_detail] == err_detail_not_found

def test_get_tasks_by_status(client):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    task3 = Task(cnst.name_task3, cnst.description_task3, True)
    tasks = [task1, task2, task3]
    for task in tasks:
        response = client.post(
            p_tasks,
            json=tasks_to_json(task)

        )
        assert response.status_code == 201
        task.id = response.json()[ntr_id]
    response_status_complited = client.get(
        url=f"{p_tasks}/{p_status}/",
        params=f"{p_completed}=True")
    assert response_status_complited.status_code == 200
    data = response_status_complited.json()
    assert len(data) == 2
    assert data[0][ntr_completed] is True
    assert data[1][ntr_completed] is True
    response_status_uncomplited = client.get(
        url=f"{p_tasks}/{p_status}/",
        params=f"{p_completed}=False")
    assert response_status_uncomplited.status_code == 200
    data = response_status_uncomplited.json()
    assert len(data) == 1
    assert data[0][ntr_completed] is False

def test_search_task_by_title(client):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    task3 = Task(cnst.name_task3, cnst.description_task3, True)
    tasks = [task1, task2, task3]
    for task in tasks:
        response = client.post(
            p_tasks,
            json=tasks_to_json(task)
        )
        assert response.status_code == 201
        task.id = response.json()[ntr_id]
    first_search = "иЗУчить"
    response_search_second = client.get(
        url=f"{p_tasks}/{p_search}",
        params={ntr_title : first_search}
    )
    assert response_search_second.status_code == 200
    data_first = response_search_second.json()
    assert len(data_first) == 3
    for data in data_first:
        assert first_search.lower() in data[ntr_title].lower()
    second_search = "FaStAp"
    response_search_second = client.get(
        url=f"{p_tasks}/{p_search}",
        params={ntr_title : second_search}
    )
    assert response_search_second.status_code == 200
    data_second = response_search_second.json()
    assert len(data_second) == 1
    for data in data_second:
        assert second_search.lower() in data[ntr_title].lower()

def test_search_task_by_title_not_found(client):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    task3 = Task(cnst.name_task3, cnst.description_task3, True)
    tasks = [task1, task2, task3]
    for task in tasks:
        response = client.post(
            p_tasks,
            json=tasks_to_json(task)
        )
        assert response.status_code == 201
        task.id = response.json()[ntr_id]
    search_title = cnst.name_fake
    response = client.get(
        url=f"{p_tasks}/{p_search}",
        params={ntr_title : search_title}
    )
    assert response.status_code == 200
    data = response.json()
    assert data == []

def test_sorted_tasks(client):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    task3 = Task(cnst.name_task3, cnst.description_task3, True)
    tasks = [task1, task2, task3]
    for task in tasks:
        response = client.post(
            p_tasks,
            json=tasks_to_json(task)
        )
        assert response.status_code == 201
        task.id = response.json()[ntr_id]
    response_sorted = client.get(f"{p_tasks}/{p_sorted}")
    assert response_sorted.status_code == 200
    data = response_sorted.json()
    sorted_tasks = sorted(tasks, key=lambda task : task.title)
    assert [task.title for task in sorted_tasks] == [dat[ntr_title] for dat in data]

def test_get_task_page(client):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    task3 = Task(cnst.name_task3, cnst.description_task3, True)
    task4 = Task(cnst.name_task4, cnst.description_task4, False)
    task5 = Task(cnst.name_task5, cnst.description_task5, True)
    tasks = [task1, task2, task3, task4, task5]
    for task in tasks:
        response = client.post(
            p_tasks,
            json=tasks_to_json(task)
        )
        assert response.status_code == 201
        task.id = response.json()[ntr_id]
    response_first = client.get(
        url=f"{p_tasks}/{p_page}",
        params={
            pr_limit : 2,
            pr_offset : 0
        }
    )
    assert response_first.status_code == 200
    data_first = response_first.json()
    assert len(data_first) == 2
    assert data_first[0][ntr_id] == task1.id
    assert data_first[1][ntr_id] == task2.id
    response_second = client.get(
        url=f"{p_tasks}/{p_page}",
        params={
            pr_limit : 2,
            pr_offset : 2
        }
    )
    assert response_second.status_code == 200
    data_second = response_second.json()
    assert len(data_second) == 2
    assert data_second[0][ntr_id] == task3.id
    assert data_second[1][ntr_id] == task4.id
    response_last = client.get(
        url=f"{p_tasks}/{p_page}",
        params={
            pr_limit : 2,
            pr_offset : 4
        }
    )
    assert response_last.status_code == 200
    data_last = response_last.json()
    assert len(data_last) == 1
    assert data_last[0][ntr_id] == task5.id

def test_tasks_count(client):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task2, True)
    task3 = Task(cnst.name_task3, cnst.description_task3, True)
    tasks = [task1, task2, task3]
    for task in tasks:
        response = client.post(
            p_tasks,
            json=tasks_to_json(task)
        )
        assert response.status_code == 201
        task.id = response.json()[ntr_id]
    response_count = client.get(f"{p_tasks}/{p_count}")
    assert response_count.status_code == 200
    assert response_count.json() == 3

def test_get_task_page_invalid_limit(client):
    response_first = client.get(
        url=f"{p_tasks}/{p_page}",
        params={
            pr_limit : 999,
            pr_offset : 0
        }
    )
    assert response_first.status_code == 422
    response_second = client.get(
        url=f"{p_tasks}/{p_page}",
        params={
            pr_limit : 0,
            pr_offset : 0
        }
    )
    assert response_second.status_code == 422
    response_thirst = client.get(
        url=f"{p_tasks}/{p_page}",
        params={
            pr_limit : -999,
            pr_offset : 0
        }
    )
    assert response_thirst.status_code == 422

def test_get_task_page_invalid_offset(client):
    response_first = client.get(
        url=f"{p_tasks}/{p_page}",
        params={
            pr_limit : 2,
            pr_offset : -1
        }
    )
    assert response_first.status_code == 422
    response_second = client.get(
        url=f"{p_tasks}/{p_page}",
        params={
            pr_limit : 2,
            pr_offset : -999
        }
    )
    assert response_second.status_code == 422
