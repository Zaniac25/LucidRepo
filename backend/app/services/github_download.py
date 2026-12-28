import logging
import shutil
import time
import zipfile
from pathlib import Path

import httpx

from app import config
from app.database import SessionLocal
from app.models import Project
from app.services.project_storage import project_dir, set_status, unpack_project
from app.services.safe_zip import UnsafeZipError

logger = logging.getLogger("lucidrepo.download")


class DownloadError(Exception):
    """A problem we can explain to the user."""


def _download_zip(owner: str, repo: str, dest: Path) -> None:
    url = f"https://codeload.github.com/{owner}/{repo}/zip/HEAD"
    deadline = time.monotonic() + config.DOWNLOAD_TIMEOUT_SECONDS
    dest.parent.mkdir(parents=True, exist_ok=True)

    with httpx.Client(
        timeout=httpx.Timeout(10.0, read=20.0),
        follow_redirects=False,
        headers={"User-Agent": "LucidRepo"},
    ) as client:
        with client.stream("GET", url) as response:
            if response.status_code == 404:
                raise DownloadError("Repository not found or not public")
            if response.status_code != 200:
                raise DownloadError(f"GitHub returned status {response.status_code}")

            size = 0
            with open(dest, "wb") as f:
                for chunk in response.iter_bytes(64 * 1024):
                    size += len(chunk)
                    if size > config.MAX_DOWNLOAD_BYTES:
                        raise DownloadError("Repository is too large to download")
                    if time.monotonic() > deadline:
                        raise DownloadError("Download took too long")
                    f.write(chunk)


def download_github_project(project_id: int) -> None:
    """Background task. It needs its own database session, because the request's session is closed."""
    db = SessionLocal()
    base = project_dir(project_id)
    try:
        project = db.get(Project, project_id)
        if project is None or project.source_type != "github":
            return
        project.status = "downloading"
        db.commit()

        owner, repo = project.source_url.removeprefix("https://github.com/").split("/")

        shutil.rmtree(base, ignore_errors=True)
        zip_path = base / "download.zip"

        _download_zip(owner, repo, zip_path)
        unpack_project(project_id, zip_path, strip_top_level=True)
        set_status(db, project_id, "ready", None)

    except (DownloadError, UnsafeZipError) as exc:
        shutil.rmtree(base, ignore_errors=True)
        set_status(db, project_id, "failed", str(exc))
    except httpx.HTTPError:
        shutil.rmtree(base, ignore_errors=True)
        set_status(db, project_id, "failed", "Could not reach GitHub")
    except zipfile.BadZipFile:
        shutil.rmtree(base, ignore_errors=True)
        set_status(db, project_id, "failed", "Downloaded file is not a valid ZIP")
    except Exception:
        # The real error goes to the server log, never to the user.
        logger.exception("Unexpected error while downloading project %s", project_id)
        shutil.rmtree(base, ignore_errors=True)
        set_status(db, project_id, "failed", "Unexpected error while downloading the repository")
    finally:
        db.close()