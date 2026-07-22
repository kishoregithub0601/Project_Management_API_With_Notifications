from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Project, User,ProjectMember,Task
from app.schemas import ProjectCreate, ProjectResponse,ProjectUpdate
from app.dependencies import get_current_user
from app.utils.role_checker import RoleChecker
from app.utils.activity_logger import log_activity
from typing import List
from app.utils.audit_logger import log_audit
from app.utils.notification_helper import create_notification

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
    log_activity(
        db=db,
        user_id=current_user.id,
        action="PROJECT_CREATED",
        entity_type="Project",
        entity_id=new_project.id,
        description=f"Project '{new_project.name}' created"
)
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
    old_name = existing_project.name
    old_description = existing_project.description
    if project.name is not None:
        existing_project.name = project.name

    if project.description is not None:
        existing_project.description = project.description

    db.commit()
    db.refresh(existing_project)
    # Activity Log
    log_activity(
        db=db,
        user_id=current_user.id,
        action="PROJECT_UPDATED",
        entity_type="Project",
        entity_id=existing_project.id,
        description=f"Project '{existing_project.name}' updated"
    )

# Audit Log - Name
    if old_name != existing_project.name:
        log_audit(
            db=db,
            entity_type="Project",
            entity_id=existing_project.id,
            field_name="name",
            old_value=old_name,
            new_value=existing_project.name,
            changed_by=current_user.id
    )

# Audit Log - Description
    if old_description != existing_project.description:
        log_audit(
            db=db,
            entity_type="Project",
            entity_id=existing_project.id,
            field_name="description",
            old_value=old_description,
            new_value=existing_project.description,
            changed_by=current_user.id
    )

# Notification
    members = db.query(ProjectMember).filter(
    ProjectMember.project_id == existing_project.id
    ).all()

    for member in members:
        create_notification(
            db=db,
            user_id=member.user_id,
            title="Project Updated",
            message=f"Project '{existing_project.name}' has been updated."
    )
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
    log_activity(
        db=db,
        user_id=current_user.id,
        action="PROJECT_DELETED",
        entity_type="Project",
        entity_id=project.id,
        description=f"Project '{project.name}' deleted"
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