from dataclasses import dataclass

print("\t=== Список задач ===")

tasks = [] # спиосок задач

# Класс с данными о задаче
@dataclass
class Task:
    name: str
    completed: bool = False
    description: str = ""

# Показать список задач
def show_tasks():
    print()
    print("\tТекущие задачи:")
    if len(tasks) == 0:
        print("\tСписок задач пуст.")
    else:
        i = 1
        for task in tasks:
            print(f"\t{i}. - {'[Выполнена]' if task.completed else '[ ]'} {task.name} {'- ' + task.description if task.description else ''}")
            i += 1

# Добавить задачу в список
def add_task(name, description=""):
    task = Task(name=name, description=description)
    tasks.append(task)
    print()
    print(f"\tЗадача '{name}' добавлена.")

# Отметить задачу как выполненную
def mark_task_completed(task_number):
    if 1 <= task_number <= len(tasks):
        tasks[task_number - 1].completed = True
        print()
        print(f"\tЗадача '{tasks[task_number - 1].name}' отмечена как выполненная.")
    else:
        print("\tНеверный номер задачи.")

# Удалить задачу из списка
def delete_task(task_number):
    if 1 <= task_number <= len(tasks):
        removed_task = tasks.pop(task_number - 1)
        print()
        print(f"\tЗадача '{removed_task.name}' удалена.")
    else:
        print("\tНеверный номер задачи.")

while True:
    print("""
    \t1. Показать Задачи
    \t2. Добавить задачу
    \t3. Отметить выполненной задачу
    \t4. Удалить задачу
    \t0. Выйти из программы
        """)
    try:
        choice = input("\tВыберите действие: ")
    except KeyboardInterrupt:
        print("\tПрограмма завершена.")
        break

    match choice:
        case "1":
            show_tasks()
        case "2":
            task = input("\tВведите задачу: ")
            description = input("\tВведите описание задачи (необязательно): ")
            add_task(task, description)
        case "3":
            show_tasks()
            task_number = int(input("\tВведите номер задачи, которую хотите отметить выполненной: "))
            mark_task_completed(task_number)
        case "4":
            show_tasks()
            task_number = int(input("\tВведите номер задачи, которую хотите удалить: "))
            delete_task(task_number)
        case "0":
            print("\tВыход из программы.")
            break
        case _:
            print("\tНеверный выбор. Пожалуйста, выберите действие из списка.")
            
