from pathlib import Path
from dotenv import load_dotenv
import subprocess
import pytest_asyncio
from task_manager.database import engine

load_dotenv(Path(__file__).resolve().parents[1] / ".env.tests")

def pytest_sessionstart(session):
    project_root = Path(__file__).resolve().parents[1]

    subprocess.run(
        ["alembic", "upgrade", "head"],
        cwd=project_root,
        check=True,
    )

@pytest_asyncio.fixture(autouse=True)
async def dispose_async_engine():
    yield
    await engine.dispose()