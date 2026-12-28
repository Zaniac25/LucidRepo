import io
import os
import zipfile

os.environ.setdefault("SECRET_KEY", "test-only-secret")

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import config, models
from app.database import Base, get_db
from app.dependencies import get_current_user
from app.routers import projects
from app.services import zip_upload


@pytest.fixture
def client(tmp_path, monkeypatch):
    """A test app with a temporary database and storage folder."""
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}", connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    monkeypatch.setattr(config, "STORAGE_DIR", tmp_path / "storage")
    monkeypatch.setattr(zip_upload, "SessionLocal", Session)

    def test_db():
        with Session() as db:
            yield db

    app = FastAPI()
    app.include_router(projects.router)
    app.dependency_overrides[get_db] = test_db
    app.dependency_overrides[get_current_user] = lambda: models.User(id=1)
    yield TestClient(app)
    engine.dispose()


def make_zip(files):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as zf:
        for name, data in files.items():
            zf.writestr(name, data)
    return buffer.getvalue()


def upload(client, data, filename="demo.zip"):
    return client.post("/projects/upload", files={"file": (filename, data)})


def source_of(project_id):
    return config.STORAGE_DIR / "projects" / str(project_id) / "source"


@pytest.mark.parametrize(
    "files",
    [
        {"app.py": b"x", "pkg/util.py": b"y"},
        {"demo/app.py": b"x", "demo/pkg/util.py": b"y", "__MACOSX/demo/._app.py": b"z"},
    ],
    ids=["flat", "wrapped-in-folder"],
)
def test_upload_extracts_files(client, files):
    response = upload(client, make_zip(files))
    assert response.status_code == 201
    project_id = response.json()["id"]

    assert client.get(f"/projects/{project_id}").json()["status"] == "ready"
    assert (source_of(project_id) / "app.py").exists()
    assert (source_of(project_id) / "pkg" / "util.py").exists()
    assert not (source_of(project_id) / "__MACOSX").exists()


@pytest.mark.parametrize(
    "data",
    [b"not a zip", make_zip({"../evil.txt": b"x"}), make_zip({})],
    ids=["not-a-zip", "zip-slip", "empty"],
)
def test_bad_zip_is_marked_failed(client, data):
    project_id = upload(client, data).json()["id"]
    project = client.get(f"/projects/{project_id}").json()
    assert project["status"] == "failed"
    assert project["error_message"]
    assert not source_of(project_id).exists()


def test_wrong_extension_and_too_large_are_rejected(client, monkeypatch):
    assert upload(client, b"x", "demo.rar").status_code == 400
    monkeypatch.setattr(config, "MAX_DOWNLOAD_BYTES", 10)
    assert upload(client, b"x" * 11).status_code == 413
    assert client.get("/projects").json() == []
