"""Helpers shared by every way of adding a project (GitHub or ZIP upload)."""
import shutil
from pathlib import Path

from app import config
from app.models import Project
from app.services.safe_zip import extract_zip_safely


def project_dir(project_id: int) -> Path:
    return config.STORAGE_DIR / "projects" / str(project_id)


def set_status(db, project_id: int, status: str, error: str | None) -> None:
    project = db.get(Project, project_id)
    if project is None:
        # The user deleted the project while we were working on it.
        shutil.rmtree(project_dir(project_id), ignore_errors=True)
        return
    project.status = status
    project.error_message = error
    db.commit()


def unpack_project(project_id: int, zip_path: Path, *, strip_top_level: bool) -> dict:
    """Extract the ZIP into <project>/source, then remove the ZIP."""
    base = project_dir(project_id)
    partial = base / "source.partial"
    stats = extract_zip_safely(
        zip_path,
        partial,
        strip_top_level=strip_top_level,
        max_entries=config.MAX_ENTRIES,
        max_total_bytes=config.MAX_UNCOMPRESSED_BYTES,
        max_file_bytes=config.MAX_FILE_BYTES,
    )
    partial.rename(base / "source")
    zip_path.unlink(missing_ok=True)
    return stats
