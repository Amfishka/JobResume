from task_manager.task import Task

name_task = "Изучить Python"
description_task = "Разобраться с Python"

def test_mark_completed():
    task = Task(name_task, description_task)
    task.mark_completed()
    assert task.completed is True

def test_mark_uncompleted():
    task = Task(name_task, description_task, True)
    task.mark_uncompleted()
    assert task.completed is False

def test_task_default_completed():
    task =Task(name_task, description_task)
    assert task.completed is False

def test_task_completed_argument():
    task =Task(name_task, description_task, True)
    assert task.completed is True