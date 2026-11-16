from .task import Task
from .task_repository import TaskRepository

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from .models.task_model import TaskModel


class PostgresTaskRepository(TaskRepository):

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    @staticmethod
    def model_to_task(model: TaskModel) -> Task:
        return Task(
            title=model.title,
            description=model.description,
            completed=model.completed,
            id=model.id,
        )

    async def get_task_by_id(self, task_id: int) -> Task | None:
        statement = select(TaskModel).where(TaskModel.id == task_id)
        result = await self.session.execute(statement)
        task_model = result.scalar_one_or_none()

        if task_model is None:
            return None

        return self.model_to_task(task_model)

    async def add_task(self, task: Task) -> None:
        model = TaskModel(
            title=task.title,
            description=task.description,
            completed=task.completed,
        )

        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)

        task.id = model.id

    async def delete_task(self, task_id: int) -> None:
        statement = select(TaskModel).where(TaskModel.id == task_id)
        corut = await self.session.execute(statement)
        model = corut.scalar_one_or_none()

        if model is not None:
            await self.session.delete(model)
            await self.session.flush()

    async def update_task(
        self,
        task_id: int,
        new_title: str,
        new_description: str
    ) -> None:
        statement = select(TaskModel).where(TaskModel.id == task_id)
        corut = await self.session.execute(statement)
        model = corut.scalar_one_or_none()

        if model is not None:
            model.title = new_title
            model.description = new_description

    async def update_task_status(self, task_id: int, completed: bool) -> None:
        statement = select(TaskModel).where(TaskModel.id == task_id)
        corut = await self.session.execute(statement)
        model = corut.scalar_one_or_none()

        if model is not None:
            model.completed = completed

    async def get_all_tasks(self) -> list[Task]:
        statement = select(TaskModel)
        corut = await self.session.execute(statement)
        models = corut.scalars().all()
        return [self.model_to_task(model) for model in models]

    async def search_tasks_by_title(self, title: str) -> list[Task]:
        escaped_title = (
            title.replace("\\", "\\\\")
            .replace("%", "\\%")
            .replace("_", "\\_")
        )

        statement = select(TaskModel).where(
            TaskModel.title.ilike(f"%{escaped_title}%", escape="\\")
        )

        corut = await self.session.execute(statement)
        models = corut.scalars().all()

        return [self.model_to_task(model) for model in models]

    async def get_tasks_by_status(self, completed: bool) -> list[Task]:
        statement = select(TaskModel).where(
            TaskModel.completed == completed
        )

        corut = await self.session.execute(statement)
        models = corut.scalars().all()

        return [self.model_to_task(model) for model in models]

    async def get_tasks_sorted_by_title(self) -> list[Task]:
        statement = select(TaskModel).order_by(TaskModel.title.asc())

        corut = await self.session.execute(statement)
        models = corut.scalars().all()

        return [self.model_to_task(model) for model in models]

    async def get_tasks_page(self, limit: int, offset: int) -> list[Task]:
        statement = (
            select(TaskModel)
            .order_by(TaskModel.id.asc())
            .limit(limit)
            .offset(offset)
        )

        corut = await self.session.execute(statement)
        models = corut.scalars().all()

        return [self.model_to_task(model) for model in models]

    async def get_tasks_count(self) -> int:
        statement = select(func.count()).select_from(TaskModel)
        result = await self.session.execute(statement)
        return result.scalar_one()