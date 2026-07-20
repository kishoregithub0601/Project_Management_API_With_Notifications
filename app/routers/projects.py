from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Project, User,ProjectMember,Task
from app.schemas import ProjectCreate, ProjectResponse,ProjectUpdate
from app.dependencies import get_current_user
from app.utils.role_checker import RoleChecker
from typing import List

router = APIRouter(
    prefix="/projects",
    tags=["Projects"]
)

admin_manager = RoleChecker(["Admin", "Manager"])
@router.post(
    "/",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED
)
def create_project(
    project: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_manager)
):
    new_project = Project(
        name=project.name,
        description=project.description,
        created_by=current_user.id
    )

    db.add(new_project)
    db.commit()
    db.refresh(new_project)

    return new_project
@router.get(
    "/",
    response_model=List[ProjectResponse]
)
def get_all_projects(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Admin and Manager can view all projects
    if current_user.role in ["Admin", "Manager"]:
        return db.query(Project).all()

    # Members can view only assigned projects
    projects = (
        db.query(Project)
        .join(ProjectMember, Project.id == ProjectMember.project_id)
        .filter(ProjectMember.user_id == current_user.id)
        .all()
    )

    return projects
@router.put(
    "/{project_id}",
    response_model=ProjectResponse
)
def update_project(
    project_id: int,
    project: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_manager)
):
    existing_project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if not existing_project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    if project.name is not None:
        existing_project.name = project.name

    if project.description is not None:
        existing_project.description = project.description

    db.commit()
    db.refresh(existing_project)

    return existing_project
@router.delete(
    "/{project_id}",
    status_code=status.HTTP_200_OK
)
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_manager)
):
    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    db.delete(project)
    db.commit()

    return {
        "message": "Project deleted successfully"
    }
@router.get(
    "/{project_id}/analytics"
)
def project_analytics(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_manager)
):
    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    tasks = db.query(Task).filter(
        Task.project_id == project_id
    ).all()

    total_tasks = len(tasks)
    pending = len([t for t in tasks if t.status == "Pending"])
    in_progress = len([t for t in tasks if t.status == "In Progress"])
    completed = len([t for t in tasks if t.status == "Completed"])

    return {
        "project_id": project_id,
        "project_name": project.name,
        "total_tasks": total_tasks,
        "pending_tasks": pending,
        "in_progress_tasks": in_progress,
        "completed_tasks": completed
    }