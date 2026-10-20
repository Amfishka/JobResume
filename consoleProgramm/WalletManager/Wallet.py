
import json
from pathlib import Path
from datetime import date

DATA_FILE_PATH = Path("consoleProgramm/WalletManager/expenses.json")

# Загрузка расходов из файла
def load_expenses(DATA_FILE):
    if  not DATA_FILE.exists():
        return []
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            return json.load(file)
    except json.JSONDecodeError:
        print("Ошибка: файл данных повреждён. Данные не загружены.")
        return []
    except PermissionError:
        print("Ошибка: нет доступа к файлу данных. Данные не загружены.")
        return []

# Сохранение расходов в файл
def save_expenses(expenses):
    with DATA_FILE_PATH.open("w", encoding="utf-8") as file:
        json.dump(expenses, file, ensure_ascii=False, indent=4)

# Добавление расхода с вводом данных пользователем
def add_expense_from_user(expenses, save=True):
    try:
        amount = float(input("Сумма расхода: ").replace(",", ".").strip())
    except ValueError:
        print("Ошибка: введи корректную сумму.")
        return

    if amount <= 0:
        print("Сумма должна быть больше нуля.")
        return

    category = input("Категория: ").strip()
    if not category:
        print("Категория не может быть пустой.")
        return
    
    description = input("Описание: ").strip()

    add_expense(expenses, amount, category, description, save=save)

# Добавление расхода с передачей параметров и сохранением
def add_expense(expenses, amount, category, description, save=False):
    expense = {
        "amount": round(amount, 2),
        "category": category,
        "description": description,
        "date": date.today().isoformat()
    }

    expenses.append(expense)
    if save:
        save_expenses(expenses)

    print("Расход добавлен!")

# Показать все расходы
def show_expenses(expenses):
    if not expenses:
        print("Расходов пока нет.")
        return

    for index, expense in enumerate(expenses, start=1):
        print(
            f"{index}. {expense['date']} | "
            f"{expense['category']} | "
            f"{expense['description']} | "
            f"{expense['amount']:.2f}"
        )

# Показать общую сумму расходов
def show_total(expenses):
    total = sum(expense["amount"] for expense in expenses)
    print(f"Всего потрачено: {total:.2f}")

# Показать статистику по категориям
def show_category_statistics(expenses):
    if not expenses:
        print("Расходов пока нет.")
        return

    category_totals = {}
    for expense in expenses:
        category = expense["category"]
        amount = expense["amount"]
        category_totals[category] = category_totals.get(category, 0) + amount

    print("\nСтатистика по категориям:")
    for category, total in category_totals.items():
        print(f"{category}: {total:.2f}")

# Удаление расхода из списка
def delete_expense(expenses, numDelete = -1, save=True):
    if not expenses:
        print("Расходов пока нет.")
        return
    if save:
        show_expenses(expenses)
    try:
        index = int(input("Введите номер расхода для удаления: ")) - 1 if save else numDelete;
        if 0 <= index < len(expenses):
            removed_expense = expenses.pop(index)
            if save:
                save_expenses(expenses)
            print(f"Расход '{removed_expense['description']}' удалён.")
        else:
            print("Ошибка: неверный номер.")
    except ValueError:
        print("Ошибка: введи корректный номер.")

# Фильтрация расходов по категории
def filter_expenses_by_category(expenses):
    if not expenses:
        print("Расходов пока нет.")
        return
    
    category = input("Введите категорию для фильтрации: ").strip()

    if not category:
        print("Категория не может быть пустой.")
        return
    
    filtered_expenses = [expense for expense in expenses if expense["category"].lower() == category.lower()]

    if not filtered_expenses:
        print(f"Расходов в категории '{category}' не найдено.")
        return

    print(f"\nРасходы в категории '{category}':")
    for index, expense in enumerate(filtered_expenses, start=1):
        print(
            f"{index}. {expense['date']} | "
            f"{expense['description']} | "
            f"{expense['amount']:.2f}"
        )
    total = sum(expense["amount"] for expense in filtered_expenses)
    print(f"Всего в категории: {total:.2f}")

# Фильтрация расходов по дате
def filter_expenses_by_date(expenses):
    if not expenses:
        print("Расходов пока нет.")
        return

    date_input = input("Введите дату для фильтрации (в формате ГГГГ-ММ-ДД): ").strip()

    try:
        filter_date = date.fromisoformat(date_input)
    except ValueError:
        print("Ошибка: неверный формат даты.")
        return

    filtered_expenses = [expense for expense in expenses if  expense["date"] == date_input]

    if not filtered_expenses:
        print(f"Расходов на дату '{filter_date}' не найдено.")
        return

    print(f"\nРасходы на дату '{filter_date}':")
    for index, expense in enumerate(filtered_expenses, start=1):
        print(
            f"{index}. {expense['category']} | "
            f"{expense['description']} | "
            f"{expense['amount']:.2f}"
        )
    total = sum(expense["amount"] for expense in filtered_expenses)
    print(f"Всего на дату: {total:.2f}")

def main():
    expenses = load_expenses(DATA_FILE_PATH)

    while True:
        print("\n========== МОИ ФИНАНСЫ ==========")
        print("1. Добавить расход")
        print("2. Показать все расходы")
        print("3. Показать общую сумму")
        print("4. Статистика по категориям")
        print("5. Фильтровать расходы по категории")
        print("6. Фильтровать расходы по дате")
        print("7. Удалить расход")
        print("0. Выход")

        choice = input("Выберите действие: ").strip()
        print()

        if choice == "1":
            add_expense_from_user(expenses)
        elif choice == "2":
            show_expenses(expenses)
        elif choice == "3":
            show_total(expenses)
        elif choice == "4":
            show_category_statistics(expenses)
        elif choice == "5":
            filter_expenses_by_category(expenses)
        elif choice == "6":
            filter_expenses_by_date(expenses)
        elif choice == "7":
            delete_expense(expenses)
        elif choice == "0":
            print("До свидания!")
            break
        else:
            print("Неизвестная команда.")
        

if __name__ == "__main__":
    main()
