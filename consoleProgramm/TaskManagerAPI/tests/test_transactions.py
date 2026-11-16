import pytest

from task_manager.database import SessionLocal
from task_manager.dependencies import get_db
from task_manager.models.task_model import TaskModel

async def test_get_db_rollback():
    db_generator = get_db()
    db = await db_generator.__anext__()

    task = TaskModel(
        title="Rollback test",
        description="This task must not be saved",
        completed=False,
    )

    try:
        db.add(task)
        await db.flush()

        task_id = task.id
        assert task_id is not None

        with pytest.raises(RuntimeError):
            await db_generator.athrow(RuntimeError("Test rollback"))

        async with SessionLocal() as check_db:
            saved_task = await check_db.get(TaskModel, task_id)
            assert saved_task is None

    finally:
        await db.close()

async def test_get_db_commit():
    db_generator = get_db()
    db = await db_generator.__anext__()

    task = TaskModel(
        title="Commit test",
        description="This task must be saved",
        completed=False,
    )

    db.add(task)
    await db.flush()

    task_id = task.id
    assert task_id is not None

    with pytest.raises(StopAsyncIteration):
        await db_generator.__anext__()

    async with SessionLocal() as check_db:
        saved_task = await check_db.get(TaskModel, task_id)
        assert saved_task is not None
        assert saved_task.title == "Commit test"