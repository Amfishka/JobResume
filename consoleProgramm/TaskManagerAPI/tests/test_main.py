import pytest
import task_manager.main as mn
from task_manager.task_service import TaskService
import constants_for_fake as cnst
from constants_for_fake import FakeRepository
from task_manager.task import Task

def test_show_page_task_empty(monkeypatch, capsys):
    repository = FakeRepository()
    ts = TaskService(repository)
    calls = 0
    def fake_input(str):
        nonlocal calls
        calls += 1
    monkeypatch.setattr("builtins.input", fake_input)
    mn.show_task_page(ts)
    captured = capsys.readouterr()
    assert "Нет задач" in captured.out
    assert calls == 0
    
def test_show_page_task_first_view(monkeypatch, capsys):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task3, True)
    task3 = Task(cnst.name_task3, cnst.description_task3, False)
    repository = FakeRepository()
    ts = TaskService(repository)
    monkeypatch.setattr("builtins.input", lambda _: "0")
    ts.add_task(task1)
    ts.add_task(task2)
    ts.add_task(task3)
    mn.show_task_page(ts)
    captured = capsys.readouterr()
    assert "Страница 1 из 1" in captured.out
    assert task1.title in captured.out
    assert task1.description in captured.out   
    assert task2.title in captured.out
    assert task2.description in captured.out
    assert task3.title in captured.out
    assert task3.description in captured.out
    
def test_show_page_task_next_page(monkeypatch, capsys):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task3, True)
    task3 = Task(cnst.name_task3, cnst.description_task3, False)
    task4 = Task(cnst.name_task4, cnst.description_task4, False)
    task5 = Task(cnst.name_task5, cnst.description_task5, True)
    task6 = Task(cnst.name_task6, cnst.description_task6, False)
    repository = FakeRepository()
    ts = TaskService(repository)
    values = iter(["n", "0"])
    captured_between = [] # Список выводов
    def fake_input(prompt):
        captured_between.append(capsys.readouterr().out)
        return next(values)
    monkeypatch.setattr("builtins.input", fake_input)
    ts.add_task(task1)
    ts.add_task(task2)
    ts.add_task(task3)
    ts.add_task(task4)
    ts.add_task(task5)
    ts.add_task(task6)
    mn.show_task_page(ts)
    assert len(captured_between) == 2
    page1 = captured_between[0]
    page2 = captured_between[1]
    assert "Страница 1 из 2" in page1
    assert task1.title in page1
    assert task1.description in page1  
    assert task2.title in page1
    assert task2.description in page1
    assert task3.title in page1
    assert task3.description in page1
    assert task4.title in page1
    assert task4.description in page1
    assert task5.title in page1
    assert task5.description in page1
    assert "Страница 2 из 2" in page2
    assert task6.title in page2
    assert task6.description in page2

def test_show_page_task_previous_page(monkeypatch, capsys):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task3, True)
    task3 = Task(cnst.name_task3, cnst.description_task3, False)
    task4 = Task(cnst.name_task4, cnst.description_task4, False)
    task5 = Task(cnst.name_task5, cnst.description_task5, True)
    task6 = Task(cnst.name_task6, cnst.description_task6, False)
    repository = FakeRepository()
    ts = TaskService(repository)
    values = iter(["n", "p",  "0"])
    captured_between = [] # Список выводов
    def fake_input(prompt):
        captured_between.append(capsys.readouterr().out)
        return next(values)
    monkeypatch.setattr("builtins.input", fake_input)
    ts.add_task(task1)
    ts.add_task(task2)
    ts.add_task(task3)
    ts.add_task(task4)
    ts.add_task(task5)
    ts.add_task(task6)
    mn.show_task_page(ts)
    assert len(captured_between) == 3
    page1 = captured_between[0]
    page2 = captured_between[1]
    page3 = captured_between[2]
    assert "Страница 1 из 2" in page1
    assert task6.title not in page1
    assert task6.description not in page1
    assert "Страница 2 из 2" in page2
    assert task6.title in page2
    assert task6.description in page2
    assert "Страница 1 из 2" in page3
    assert task6.title not in page3
    assert task6.description not in page3

def test_show_page_task_select_page(monkeypatch, capsys):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task3, True)
    task3 = Task(cnst.name_task3, cnst.description_task3, False)
    task4 = Task(cnst.name_task4, cnst.description_task4, False)
    task5 = Task(cnst.name_task5, cnst.description_task5, True)
    task6 = Task(cnst.name_task6, cnst.description_task6, False)
    repository = FakeRepository()
    ts = TaskService(repository)
    values = iter(["s", "2",  "0"])
    captured_between = [] # Список выводов
    def fake_input(prompt):
        if "Введите номер страницы" not in prompt:
            captured_between.append(capsys.readouterr().out)
        return next(values)
    monkeypatch.setattr("builtins.input", fake_input)
    ts.add_task(task1)
    ts.add_task(task2)
    ts.add_task(task3)
    ts.add_task(task4)
    ts.add_task(task5)
    ts.add_task(task6)
    mn.show_task_page(ts)
    assert len(captured_between) == 2
    page1 = captured_between[0]
    page2 = captured_between[1]
    assert "Страница 1 из 2" in page1
    assert "Страница 2 из 2" in page2
    assert task6.title in page2
    assert task6.description in page2
   
def test_show_page_task_select_invalid_page(monkeypatch, capsys):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task3, True)
    task3 = Task(cnst.name_task3, cnst.description_task3, False)
    task4 = Task(cnst.name_task4, cnst.description_task4, False)
    task5 = Task(cnst.name_task5, cnst.description_task5, True)
    task6 = Task(cnst.name_task6, cnst.description_task6, False)
    repository = FakeRepository()
    ts = TaskService(repository)
    values = iter(["s", "3", "p", "0"])
    captured_between = [] # Список выводов
    def fake_input(prompt):
        if "Введите номер страницы" not in prompt:
            captured_between.append(capsys.readouterr().out)
        return next(values)
    monkeypatch.setattr("builtins.input", fake_input)
    ts.add_task(task1)
    ts.add_task(task2)
    ts.add_task(task3)
    ts.add_task(task4)
    ts.add_task(task5)
    ts.add_task(task6)
    mn.show_task_page(ts)
    assert len(captured_between) == 3
    page1 = captured_between[0]
    page2 = captured_between[1]
    page3 = captured_between[2]
    assert "Страница 1 из 2" in page1
    assert "Не удалось перейти на страницу" in page2
    assert "Это первая страница" in page3

def test_show_page_task_last_page(monkeypatch, capsys):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task3, True)
    task3 = Task(cnst.name_task3, cnst.description_task3, False)
    repository = FakeRepository()
    ts = TaskService(repository)
    values = iter(["n", "0"])
    captured_between = [] # Список выводов
    def fake_input(prompt):
        captured_between.append(capsys.readouterr().out)
        return next(values)
    monkeypatch.setattr("builtins.input", fake_input)
    ts.add_task(task1)
    ts.add_task(task2)
    ts.add_task(task3)
    mn.show_task_page(ts)
    assert len(captured_between) == 2
    page1 = captured_between[0]
    page2 = captured_between[1]
    assert "Страница 1 из 1" in page1
    assert "Это последняя страница" in page2

def test_show_page_task_first_page(monkeypatch, capsys):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task3, True)
    task3 = Task(cnst.name_task3, cnst.description_task3, False)
    repository = FakeRepository()
    ts = TaskService(repository)
    values = iter(["p", "0"])
    captured_between = [] # Список выводов
    def fake_input(prompt):
        captured_between.append(capsys.readouterr().out)
        return next(values)
    monkeypatch.setattr("builtins.input", fake_input)
    ts.add_task(task1)
    ts.add_task(task2)
    ts.add_task(task3)
    mn.show_task_page(ts)
    assert len(captured_between) == 2
    page1 = captured_between[0]
    page2 = captured_between[1]
    assert "Страница 1 из 1" in page1
    assert "Это первая страница" in page2

def test_show_page_task_invalid_action(monkeypatch, capsys):
    task1 = Task(cnst.name_task, cnst.description_task, False)
    task2 = Task(cnst.name_task2, cnst.description_task3, True)
    task3 = Task(cnst.name_task3, cnst.description_task3, False)
    repository = FakeRepository()
    ts = TaskService(repository)
    values = iter(["x", "0"])
    captured_between = [] # Список выводов
    def fake_input(prompt):
        captured_between.append(capsys.readouterr().out)
        return next(values)
    monkeypatch.setattr("builtins.input", fake_input)
    ts.add_task(task1)
    ts.add_task(task2)
    ts.add_task(task3)
    mn.show_task_page(ts)
    assert len(captured_between) == 2
    page1 = captured_between[0]
    page2 = captured_between[1]
    assert "Страница 1 из 1" in page1
    assert "Неверный ввод. Попробуйте снова" in page2
