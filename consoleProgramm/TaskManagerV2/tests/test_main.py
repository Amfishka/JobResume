import task_manager.main as mn
import task_manager.task_service as ts
import task_manager.my_database as db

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


    