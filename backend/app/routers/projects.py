import shutil

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    File,
    HTTPException,
    Response,
    UploadFile,
    status,
)
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import config, models, schemas
from app.database import get_db
from app.dependencies import get_current_user
from app.services.github_download import download_github_project
from app.services.project_storage import project_dir
from app.services.zip_upload import process_zip_project

router = APIRouter(prefix="/projects", tags=["projects"])


def get_owned_project(project_id: int, db: Session, user: models.User) -> models.Project:
    project = db.scalar(
        select(models.Project).where(
            models.Project.id == project_id,
            models.Project.owner_id == user.id,
        )
    )
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return project


@router.post("", response_model=schemas.ProjectOut, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: schemas.ProjectCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    url = payload.github_url

    existing = db.scalar(
        select(models.Project).where(
            models.Project.owner_id == current_user.id,
            models.Project.source_url == url,
        )
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You already added this repository",
        )

    project = models.Project(
        owner_id=current_user.id,
        name=url.rsplit("/", 1)[1],
        source_type="github",
        source_url=url,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    background_tasks.add_task(download_github_project, project.id)
    return project


@router.post("/upload", response_model=schemas.ProjectOut, status_code=status.HTTP_201_CREATED)
def upload_project(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    filename = (file.filename or "").replace("\\", "/").rsplit("/", 1)[-1]
    if not filename.lower().endswith(".zip"):
        raise HTTPException(status_code=400, detail="Please upload a .zip file")
    if file.size is not None and file.size > config.MAX_DOWNLOAD_BYTES:
        raise HTTPException(status_code=413, detail="ZIP file is too large")

    project = models.Project(
        owner_id=current_user.id,
        name=filename[:-4][:255] or "project",
        source_type="zip",
    )
    db.add(project)
    db.commit()
    db.refresh(project)

    try:
        base = project_dir(project.id)
        shutil.rmtree(base, ignore_errors=True)
        base.mkdir(parents=True)
        # We choose the file name on disk. The user's file name is never used in a path.
        with open(base / "upload.zip", "wb") as out:
            shutil.copyfileobj(file.file, out)
    except OSError:
        db.delete(project)
        db.commit()
        shutil.rmtree(project_dir(project.id), ignore_errors=True)
        raise HTTPException(status_code=500, detail="Could not save the uploaded file")

    background_tasks.add_task(process_zip_project, project.id)
    return project


@router.get("", response_model=list[schemas.ProjectOut])
def list_projects(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return db.scalars(
        select(models.Project)
        .where(models.Project.owner_id == current_user.id)
        .order_by(models.Project.created_at.desc())
    ).all()


@router.get("/{project_id}", response_model=schemas.ProjectOut)
def get_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return get_owned_project(project_id, db, current_user)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    project = get_owned_project(project_id, db, current_user)
    db.delete(project)
    db.commit()
    shutil.rmtree(project_dir(project_id), ignore_errors=True)
    return Response(status_code=status.HTTP_204_NO_CONTENT)