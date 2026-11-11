class TaskNotFoundError(Exception):
    pass

class TaskAlreadyCompletedError(Exception):
    pass

class TaskAlreadyUnCompletedError(Exception):
    pass

class TaskEmptyTitleError(Exception):
    pass