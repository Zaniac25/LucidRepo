import logging
import shutil
import zipfile
from pathlib import Path

from app.database import SessionLocal
from app.models import Project
from app.services.project_storage import project_dir, set_status, unpack_project
from app.services.safe_zip import SKIP_DIRS, UnsafeZipError

logger = logging.getLogger("lucidrepo.upload")


def has_single_top_folder(zip_path: Path) -> bool:
    """True if every real file sits inside one wrapper folder, like 'myproject/...'."""
    tops = set()
    with zipfile.ZipFile(zip_path) as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            parts = info.filename.replace("\\", "/").split("/")
            if any(p in SKIP_DIRS for p in parts[:-1]):
                continue
            if len(parts) == 1:
                return False  # a file at the root, so there is no wrapper folder
            tops.add(parts[0])
    return len(tops) == 1


def process_zip_project(project_id: int) -> None:
    """Background task. It needs its own database session."""
    db = SessionLocal()
    base = project_dir(project_id)

    def fail(message: str) -> None:
        shutil.rmtree(base, ignore_errors=True)
        set_status(db, project_id, "failed", message)

    try:
        project = db.get(Project, project_id)
        if project is None or project.source_type != "zip":
            return

        zip_path = base / "upload.zip"
        stats = unpack_project(
            project_id, zip_path, strip_top_level=has_single_top_folder(zip_path)
        )
        if stats["files"] == 0:
            fail("The ZIP has no usable files")
            return
        set_status(db, project_id, "ready", None)

    except UnsafeZipError as exc:
        fail(str(exc))
    except zipfile.BadZipFile:
        fail("This is not a valid ZIP file")
    except (RuntimeError, NotImplementedError):
        # zipfile raises these for encrypted files and unknown compression types.
        fail("Password-protected or unsupported ZIP files cannot be opened")
    except Exception:
        logger.exception("Unexpected error while unpacking project %s", project_id)
        fail("Unexpected error while unpacking the ZIP")
    finally:
        db.close()
