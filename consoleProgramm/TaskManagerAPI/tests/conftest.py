from pathlib import Path
from dotenv import load_dotenv
import subprocess

load_dotenv(Path(__file__).resolve().parents[1] / ".env.tests")

def pytest_sessionstart(session):
    project_root = Path(__file__).resolve().parents[1]

    subprocess.run(
        ["alembic", "upgrade", "head"],
        cwd=project_root,
        check=True,
    )