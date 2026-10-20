import json

from consoleProgramm.WalletManager import Wallet
from consoleProgramm.WalletManager.Wallet import delete_expense, load_expenses, save_expenses, show_total, add_expense, add_expense_from_user

# Проверка функции show_total с несколькими расходами
def test_show_total(capsys):
    expenses = [
        {"amount": 10.50},
        {"amount": 4.50},
    ]

    show_total(expenses)
    captured = capsys.readouterr()
    assert "15.00" in captured.out

# Проверка функции show_total с пустым списком расходов
def test_show_empty_total(capsys):
    expenses = []

    show_total(expenses)
    captured = capsys.readouterr()
    assert "0.00" in captured.out

# Проверка функции show_total с расходами, где сумма имеет десятичные значения
def test_show_total_with_dot(capsys):
    expenses = [
        {"amount": 7.0},
        {"amount": 0.25},
    ]

    show_total(expenses)
    captured = capsys.readouterr()
    assert "7.25" in captured.out

# Проверка функции add_expense с добавлением расхода
def test_add_expense():
    expenses = []
    add_expense(expenses = expenses, amount=10.50, category="Еда", description="Обед", save=False)
    assert len(expenses) == 1
    assert expenses[0]["amount"] == 10.50
    assert expenses[0]["category"] == "Еда"
    assert expenses[0]["description"] == "Обед"

# Проверка функции delete_expense с удалением расхода
def test_delete_expense():
    expenses = [
    {"category": "Еда", "amount": 250, "description": "Обед"},
    {"category": "Транспорт", "amount": 100, "description": "Бензин"},
    {"category": "Книги", "amount": 500, "description": "Питон для чайников"},
    ]

    delete_expense(expenses=expenses, numDelete=0, save=False)
    assert expenses == [
        {"category": "Транспорт", "amount": 100, "description": "Бензин"},
        {"category": "Книги", "amount": 500, "description": "Питон для чайников"},
    ]

# Проверка функции delete_expense с некорректным индексом
def test_delete_expense_invalid_index(capsys):
    expenses = [
        {"category": "Еда", "amount": 250, "description": "Обед"},
        {"category": "Транспорт", "amount": 100, "description": "Бензин"},
    ]

    delete_expense(expenses=expenses, numDelete=5, save=False)
    captured = capsys.readouterr()
    assert "Ошибка: неверный номер." in captured.out
    assert len(expenses) == 2

# Проверка функции delete_expense с пустым списком расходов
def test_delete_expense_empty_list(capsys):
    expenses = []
    delete_expense(expenses=expenses, numDelete=0, save=False)
    captured = capsys.readouterr()
    assert "Расходов пока нет." in captured.out
    assert len(expenses) == 0

# Проверка функции load_expenses с некорректным JSON
def test_load_expenses_invalid_json(tmp_path, capsys):
    # Создаем временный файл с некорректным JSON
    invalid_json_file = tmp_path / "invalid_expenses.json"
    invalid_json_file.write_text("{'expenses': []}", encoding="utf-8")  # Некорректный JSON

    # Загружаем расходы из файла
    expenses = load_expenses(invalid_json_file)

    # Проверяем, что возвращается пустой список
    assert expenses == []

    # Проверяем, что выводится сообщение об ошибке
    captured = capsys.readouterr()
    assert "Ошибка: файл данных повреждён. Данные не загружены." in captured.out

# Проверка функции add_expense_from_user с некорректной суммой
def test_add_expense_invalid_amount(monkeypatch, capsys):
    expenses = []
    # Попытка добавить расход с некорректной суммой
    monkeypatch.setattr("builtins.input", lambda _: "-avc")
    add_expense_from_user(expenses=expenses, save=False)
    captured = capsys.readouterr()
    assert "Ошибка: введи корректную сумму." in captured.out
    assert len(expenses) == 0

# Проверка функции add_expense_from_user с отрицательной суммой
def test_add_expense_negative_amount(monkeypatch, capsys):
    expenses = []
    # Попытка добавить расход с отрицательной суммой
    monkeypatch.setattr("builtins.input", lambda _: "-50")
    add_expense_from_user(expenses=expenses, save=False)
    captured = capsys.readouterr()
    assert "Сумма должна быть больше нуля." in captured.out
    assert len(expenses) == 0

# Проверка функции add_expense_from_user с пустой категорией
def test_add_expense_empty_category(monkeypatch, capsys):
    expenses = []
    # Попытка добавить расход с пустой категорией
    values = iter(["100", ""])
    monkeypatch.setattr("builtins.input", lambda _: next(values))
    add_expense_from_user(expenses=expenses, save=False)
    captured = capsys.readouterr()
    assert "Категория не может быть пустой." in captured.out
    assert len(expenses) == 0

def test_add_expense_from_user_success(monkeypatch):
    expenses = []
    # Мокаем ввод пользователя для добавления расхода
    values = iter(["100", "Еда", "Обед"])
    monkeypatch.setattr("builtins.input", lambda _: next(values))
    add_expense_from_user(expenses=expenses, save=False)
    assert len(expenses) == 1
    assert expenses[0]["amount"] == 100.0
    assert expenses[0]["category"] == "Еда"
    assert expenses[0]["description"] == "Обед"

def test_save_expenses_and_load_expenses(monkeypatch, tmp_path):
    expenses = [
        {"amount": 10.50, "category": "Еда", "description": "Обед", "date": "2024-06-01"},
        {"amount": 4.50, "category": "Транспорт", "description": "Бензин", "date": "2024-06-02"},
    ]

    # Создаем временный файл для сохранения расходов
    temp_file = tmp_path / "test_expenses.json"
    monkeypatch.setattr(Wallet, "DATA_FILE_PATH", temp_file)

    # Сохраняем расходы в файл
    save_expenses(expenses)

    # Загружаем расходы из файла
    loaded_expenses = load_expenses(temp_file)

    # Проверяем, что загруженные расходы совпадают с исходными
    assert loaded_expenses == expenses
    