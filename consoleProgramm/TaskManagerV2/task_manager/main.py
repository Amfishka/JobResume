from task_manager.task import Task 
import task_manager.my_database as db
import task_manager.task_service as ts
import math

def show_menu():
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

def get_user_choice():
    show_menu()
    res = input("Выберите пункт меню: ")
    return res

def add_task(conn):
    title = input("Введите название задачи: ")
    description = input("Введите описание задачи: ")
    task = Task(title, description)
    try:
        ts.add_task(conn, task)
    except ValueError as ve:
        print(f"Задача не добавлена. Причина: {ve}")

def show_task(task: Task):
    print(f"{task.id} {task.title} {task.description} {'Выполнена' if task.completed else 'Не выполнена'}")

def show_tasks(tasks):
    if tasks:
        for task in tasks:
            show_task(task)
    else:
        print("Нет задач")

def get_task_id():
    while True:
        task_id = input("Введите id выбранной задачи: ")
        try:
            task_id = int(task_id)
            if task_id > 0:
                return task_id
            else:
                raise ValueError()
        except ValueError:
            print("Нужно ввести положительное число") 

def show_all_tasks(conn):
    tasks = ts.get_all_tasks(conn)
    show_tasks(tasks)

def search_task(conn):
    title = input("Введите название задачи: ").strip()
    if not title:
        print("Поисковый запрос не может быть пустым")
        return
    
    res = ts.search_tasks_by_title(conn, title)
    show_tasks(res)

def show_tasks_by_status(conn):
    status = input("Выполненные задачи введите 1. Невыполненные 0 ")
    if status == "1" or status == "0":
        res_status = False if status == "0" else True
    else:
        print("Неверный ввод")
        return 
    res = ts.get_tasks_by_status(conn, res_status)
    show_tasks(res)

def edit_task(conn):
    show_all_tasks(conn)
    task_id = get_task_id()
    title = input("Введите новое название: ")
    description = input("Введите новое описание: ")
    try:
        ts.edit_task(conn, task_id, title, description)
        print("Задача успешно изменена")
    except ValueError as ve:
        print(f"Задача не изменена. Причина: {ve}")

def delete_task(conn):
    show_all_tasks(conn)
    task_id = get_task_id()
    try:
        ts.delete_task(conn, task_id)
        print("Задача успешно удалена")
    except ValueError as ve:
        print(f"Задача не удалена. Причина: {ve}")
    
def task_complete(conn):
    show_all_tasks(conn)
    task_id = get_task_id()
    try:
        ts.complete_task(conn, task_id)
        print("Задача успешно изменена на выполненную")
    except ValueError as ve:
        print(f"Задача не изменена. Причина: {ve}")

def task_uncomplete(conn):
    show_all_tasks(conn)
    task_id = get_task_id()
    try:
        ts.uncomplete_task(conn, task_id)
        print("Задача успешно изменена на невыполненную")
    except ValueError as ve:
        print(f"Задача не изменена. Причина: {ve}")

def show_task_sorted(conn):
    res = ts.get_tasks_sorted_by_title(conn)
    show_tasks(res)    

def show_task_page(conn):
    limit = 5
    count_task = ts.get_tasks_count(conn)
    if count_task == 0:
        print("Нет задач")
        return
    max_page = math.ceil(count_task / limit)
    page = 1
    running = True
    while running:
        print(f"Страница {page} из {max_page}")
        offset = (page - 1) * limit
        res = ts.get_tasks_page(conn, limit, offset)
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
                            new_page = input("Введите номер страницы: ")
                            new_page = int(new_page)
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
        
def main_loop(conn):
    while True:
        choice = get_user_choice()
        match choice:
            case "1":
                print("Вы выбрали пункт 1. Добавить задачу")
                add_task(conn)
            case "2":
                print("Вы выбрали пункт 2. Показать все задачи")
                show_all_tasks(conn)
            case "3":
                print("Вы выбрали пункт 3. Найти задачу")
                search_task(conn)
            case "4":
                print("Вы выбрали пункт 4. Фильтровать задачи по статусу")
                show_tasks_by_status(conn)
            case "5":
                print("Вы выбрали пункт 5. Редактировать задачу")
                edit_task(conn)
            case "6":
                print("Вы выбрали пункт 6. Удалить задачу")
                delete_task(conn)
            case "7":
                print("Вы выбрали пункт 7. Отметить задачу выполненной")
                task_complete(conn)
            case "8":
                print("Вы выбрали пункт 8. Вернуть задачу в незавершённые")
            case "9":
                print("Вы выбрали пункт 9. Показать задачи по алфавиту")
                show_task_sorted(conn)
            case "10":
                print("Вы выбрали пункт 10. Показать страницу с задачами")
                show_task_page(conn)
            case "0":
                print("Выход")
                break
            case _:
                print("Неверный пункт")
        


def main():
    db.initialize_database()
    connect = db.create_connection()
    try:
        main_loop(connect)
    finally:
        connect.close()

if __name__ == "__main__":
    main()