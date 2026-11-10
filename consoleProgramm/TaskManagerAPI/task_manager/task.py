class Task:
    def __init__(self, title, description, completed = False, id = None):
        self.title = title
        self.description = description
        self.completed = completed
        self.id = id

    # Сделать задачу выполненной
    def mark_completed(self):
        self.completed = True

    # Сделать задачу невыполненной
    def mark_uncompleted(self):
        self.completed = False