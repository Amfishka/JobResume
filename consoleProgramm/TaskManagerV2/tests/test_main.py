import pytest
import task_manager.main as mn
import task_manager.task_service as ts
import task_manager.my_database as db
from test_my_database import task1, task2, task3, task4, task5, task6

def test_show_page_task(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
        
    conn = db.create_connection()
    db.create_table(conn)
    calls = 0
    def fake_input(str):
        nonlocal calls
        calls += 1
    monkeypatch.setattr("builtins.input", fake_input)
    try:
        mn.show_task_page(conn)
        captured = capsys.readouterr()
        assert "Нет задач" in captured.out
        assert calls == 0
    finally:
        conn.close()
    
def test_show_page_task_first_page(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
    conn = db.create_connection()
    db.create_table(conn)
    monkeypatch.setattr("builtins.input", lambda _: "0")

    try:
        ts.add_task(conn, task1)
        ts.add_task(conn, task2)
        ts.add_task(conn, task3)
        mn.show_task_page(conn)
        captured = capsys.readouterr()
        assert "Страница 1 из 1" in captured.out
        assert task1.title in captured.out
        assert task1.description in captured.out   
        assert task2.title in captured.out
        assert task2.description in captured.out
        assert task3.title in captured.out
        assert task3.description in captured.out
    finally:
        conn.close()

def test_show_page_task_next_page(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
    conn = db.create_connection()
    db.create_table(conn)
    values = iter(["n", "0"])
    captured_between = [] # Список выводов
    def fake_input(prompt):
        captured_between.append(capsys.readouterr().out)
        return next(values)
    monkeypatch.setattr("builtins.input", fake_input)

    try:
        ts.add_task(conn, task1)
        ts.add_task(conn, task2)
        ts.add_task(conn, task3)
        ts.add_task(conn, task4)
        ts.add_task(conn, task5)
        ts.add_task(conn, task6)
        mn.show_task_page(conn)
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

    finally:
        conn.close()

def test_show_page_task_previous_page(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
    conn = db.create_connection()
    db.create_table(conn)
    values = iter(["n", "p",  "0"])
    captured_between = [] # Список выводов
    def fake_input(prompt):
        captured_between.append(capsys.readouterr().out)
        return next(values)
    monkeypatch.setattr("builtins.input", fake_input)

    try:
        ts.add_task(conn, task1)
        ts.add_task(conn, task2)
        ts.add_task(conn, task3)
        ts.add_task(conn, task4)
        ts.add_task(conn, task5)
        ts.add_task(conn, task6)
        mn.show_task_page(conn)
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

    finally:
        conn.close()

def test_show_page_task_select_page(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
    conn = db.create_connection()
    db.create_table(conn)
    values = iter(["s", "2",  "0"])
    captured_between = [] # Список выводов
    def fake_input(prompt):
        if "Введите номер страницы" not in prompt:
            captured_between.append(capsys.readouterr().out)
        return next(values)
    monkeypatch.setattr("builtins.input", fake_input)

    try:
        ts.add_task(conn, task1)
        ts.add_task(conn, task2)
        ts.add_task(conn, task3)
        ts.add_task(conn, task4)
        ts.add_task(conn, task5)
        ts.add_task(conn, task6)
        mn.show_task_page(conn)
        assert len(captured_between) == 2
        page1 = captured_between[0]
        page2 = captured_between[1]
        assert "Страница 1 из 2" in page1
        assert "Страница 2 из 2" in page2
        assert task6.title in page2
        assert task6.description in page2

    finally:
        conn.close()

def test_show_page_task_select_invalid_page(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
    conn = db.create_connection()
    db.create_table(conn)
    values = iter(["s", "3", "p", "0"])
    captured_between = [] # Список выводов
    def fake_input(prompt):
        if "Введите номер страницы" not in prompt:
            captured_between.append(capsys.readouterr().out)
        return next(values)
    monkeypatch.setattr("builtins.input", fake_input)

    try:
        ts.add_task(conn, task1)
        ts.add_task(conn, task2)
        ts.add_task(conn, task3)
        ts.add_task(conn, task4)
        ts.add_task(conn, task5)
        ts.add_task(conn, task6)
        mn.show_task_page(conn)
        assert len(captured_between) == 3
        page1 = captured_between[0]
        page2 = captured_between[1]
        page3 = captured_between[2]
        assert "Страница 1 из 2" in page1
        assert "Не удалось перейти на страницу" in page2
        assert "Это первая страница" in page3

    finally:
        conn.close()

def test_show_page_task_last_page(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
    conn = db.create_connection()
    db.create_table(conn)
    values = iter(["n", "0"])
    captured_between = [] # Список выводов
    def fake_input(prompt):
        captured_between.append(capsys.readouterr().out)
        return next(values)
    monkeypatch.setattr("builtins.input", fake_input)

    try:
        ts.add_task(conn, task1)
        ts.add_task(conn, task2)
        ts.add_task(conn, task3)
        mn.show_task_page(conn)
        assert len(captured_between) == 2
        page1 = captured_between[0]
        page2 = captured_between[1]
        assert "Страница 1 из 1" in page1
        assert "Это последняя страница" in page2

    finally:
        conn.close()

def test_show_page_task_first_page(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
    conn = db.create_connection()
    db.create_table(conn)
    values = iter(["p", "0"])
    captured_between = [] # Список выводов
    def fake_input(prompt):
        captured_between.append(capsys.readouterr().out)
        return next(values)
    monkeypatch.setattr("builtins.input", fake_input)

    try:
        ts.add_task(conn, task1)
        ts.add_task(conn, task2)
        ts.add_task(conn, task3)
        mn.show_task_page(conn)
        assert len(captured_between) == 2
        page1 = captured_between[0]
        page2 = captured_between[1]
        assert "Страница 1 из 1" in page1
        assert "Это первая страница" in page2

    finally:
        conn.close()

def test_show_page_task_invalid_action(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(db, "DB_NAME", tmp_path / "test_tasks.db")
    conn = db.create_connection()
    db.create_table(conn)
    values = iter(["x", "0"])
    captured_between = [] # Список выводов
    def fake_input(prompt):
        captured_between.append(capsys.readouterr().out)
        return next(values)
    monkeypatch.setattr("builtins.input", fake_input)

    try:
        ts.add_task(conn, task1)
        ts.add_task(conn, task2)
        ts.add_task(conn, task3)
        mn.show_task_page(conn)
        assert len(captured_between) == 2
        page1 = captured_between[0]
        page2 = captured_between[1]
        assert "Страница 1 из 1" in page1
        assert "Неверный ввод. Попробуйте снова" in page2

    finally:
        conn.close()