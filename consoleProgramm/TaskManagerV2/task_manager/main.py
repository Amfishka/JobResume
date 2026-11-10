from .task import Task
from .postgres_repository import PostgresTaskRepository as potgres_tr
from .task_service import TaskService as ts
import math
import os

def show_menu() -> None:
    print('''
    ===== МЕНЕДЖЕР ЗАДАЧ =====

    1. Добавить задачу
    2. Показать все задачи
    3. Найти задачу
    4. Фильтровать задачи по статусу
    5. Редактировать задачу
    6. Удалить задачу
    7. Отметить задачу выполненной
    8. Вернуть задачу в незавершённые
    9. Показать задачи по алфавиту
    10. Показать страницу с задачами
    0. Выход
    ''')

def get_user_choice() -> str:
    show_menu()
    res = input("Выберите пункт меню: ")
    return res

def add_task(service: ts) -> None:
    title = input("Введите название задачи: ")
    description = input("Введите описание задачи: ")
    task = Task(title, description)
    try:
        service.add_task(task)
    except ValueError as ve:
        print(f"Задача не добавлена. Причина: {ve}")

def show_task(task: Task) -> None:
    print(f"{task.id} {task.title} {task.description} {'Выполнена' if task.completed else 'Не выполнена'}")

def show_tasks(tasks: list[Task]) -> None:
    if tasks:
        for task in tasks:
            show_task(task)
    else:
        print("Нет задач")

def get_task_id() -> int:
    while True:
        task_id_str = input("Введите id выбранной задачи: ")
        try:
            task_id = int(task_id_str)
            if task_id > 0:
                return task_id
            else:
                raise ValueError()
        except ValueError:
            print("Нужно ввести положительное число") 

def show_all_tasks(service: ts) -> None:
    tasks = service.get_all_tasks()
    show_tasks(tasks)

def search_task(service: ts) -> None:
    title = input("Введите название задачи: ").strip()
    if not title:
        print("Поисковый запрос не может быть пустым")
        return
    
    res = service.search_tasks_by_title(title)
    show_tasks(res)

def show_tasks_by_status(service: ts) -> None:
    status = input("Выполненные задачи введите 1. Невыполненные 0 ")
    if status == "1" or status == "0":
        res_status = False if status == "0" else True
    else:
        print("Неверный ввод")
        return 
    res = service.get_tasks_by_status(res_status)
    show_tasks(res)

def edit_task(service: ts) -> None:
    show_all_tasks(service)
    task_id = get_task_id()
    title = input("Введите новое название: ")
    description = input("Введите новое описание: ")
    try:
        service.edit_task(task_id, title, description)
        print("Задача успешно изменена")
    except ValueError as ve:
        print(f"Задача не изменена. Причина: {ve}")

def delete_task(service: ts) -> None:
    show_all_tasks(service)
    task_id = get_task_id()
    try:
        service.delete_task(task_id)
        print("Задача успешно удалена")
    except ValueError as ve:
        print(f"Задача не удалена. Причина: {ve}")
    
def task_complete(service: ts) -> None:
    show_all_tasks(service)
    task_id = get_task_id()
    try:
        service.complete_task(task_id)
        print("Задача успешно изменена на выполненную")
    except ValueError as ve:
        print(f"Задача не изменена. Причина: {ve}")

def task_uncomplete(service: ts) -> None:
    show_all_tasks(service)
    task_id = get_task_id()
    try:
        service.uncomplete_task(task_id)
        print("Задача успешно изменена на невыполненную")
    except ValueError as ve:
        print(f"Задача не изменена. Причина: {ve}")

def show_task_sorted(service: ts) -> None:
    res = service.get_tasks_sorted_by_title()
    show_tasks(res)    

def show_task_page(service: ts) -> None:
    limit = 5
    count_task = service.get_tasks_count()
    if count_task == 0:
        print("Нет задач")
        return
    max_page = math.ceil(count_task / limit)
    page = 1
    running = True
    while running:
        print(f"Страница {page} из {max_page}")
        offset = (page - 1) * limit
        res = service.get_tasks_page(limit, offset)
        show_tasks(res)
        while True:
            new_action = input(f'''Выберите действие:
    p - Предыдущая страница
    n - Следующая страница
    s - Ввести номер страницы
    0 - Выход из страничного режима
    ''')
            try:
                match new_action:
                    case "p":
                        if page > 1:
                            page = page - 1
                            break
                        else:
                            raise ValueError("Это первая страница")
                    case "n":
                        if page < max_page:
                            page = page + 1
                            break
                        else:
                            raise ValueError("Это последняя страница")
                    case "s":
                        try:
                            new_page_str = input("Введите номер страницы: ")
                            new_page = int(new_page_str)
                            if new_page > 0 and new_page <= max_page:
                                page = new_page
                                break
                            else:
                                raise ValueError(f"Нужен положительный номер страницы и не превышающий {max_page}")
                        except ValueError as ve:
                            print(f"Не удалось перейти на страницу. Причина: {ve}")                
                    case "0":
                        running = False
                        break
                    case _:
                        print("Неверный ввод. Попробуйте снова")
                        
            except ValueError as ve:
                print(f"Не удалось перейти на страницу. Причина: {ve}")
        
def main_loop(service: ts) -> None:
    while True:
        choice = get_user_choice()
        match choice:
            case "1":
                print("Вы выбрали пункт 1. Добавить задачу")
                add_task(service)
            case "2":
                print("Вы выбрали пункт 2. Показать все задачи")
                show_all_tasks(service)
            case "3":
                print("Вы выбрали пункт 3. Найти задачу")
                search_task(service)
            case "4":
                print("Вы выбрали пункт 4. Фильтровать задачи по статусу")
                show_tasks_by_status(service)
            case "5":
                print("Вы выбрали пункт 5. Редактировать задачу")
                edit_task(service)
            case "6":
                print("Вы выбрали пункт 6. Удалить задачу")
                delete_task(service)
            case "7":
                print("Вы выбрали пункт 7. Отметить задачу выполненной")
                task_complete(service)
            case "8":
                print("Вы выбрали пункт 8. Вернуть задачу в незавершённые")
                task_uncomplete(service)
            case "9":
                print("Вы выбрали пункт 9. Показать задачи по алфавиту")
                show_task_sorted(service)
            case "10":
                print("Вы выбрали пункт 10. Показать страницу с задачами")
                show_task_page(service)
            case "0":
                print("Выход")
                break
            case _:
                print("Неверный пункт")
        


def main() -> None:
    # PostgresRepository
    repository = potgres_tr(password=os.getenv("DB_PASSWORD", ""))
    try:
        repository.initialize_database()
        service = ts(repository)
        main_loop(service)
    finally:
        repository.close_connection()

if __name__ == "__main__":
    main()