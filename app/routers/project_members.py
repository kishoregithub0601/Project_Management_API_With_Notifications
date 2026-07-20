from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Project, ProjectMember, User
from app.schemas import (
    ProjectMemberCreate,
    ProjectMemberResponse
)
from app.dependencies import get_current_user
from app.utils.role_checker import RoleChecker

router = APIRouter(
    prefix="/projects",
    tags=["Project Members"]
)

admin_manager = RoleChecker(["Admin", "Manager"])
@router.post(
    "/{project_id}/members",
    response_model=ProjectMemberResponse,
    status_code=status.HTTP_201_CREATED
)
def add_member(
    project_id: int,
    member: ProjectMemberCreate,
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

    user = db.query(User).filter(
        User.id == member.user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    existing_member = db.query(ProjectMember).filter(
        ProjectMember.project_id == project_id,
        ProjectMember.user_id == member.user_id
    ).first()

    if existing_member:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already added to this project"
        )

    project_member = ProjectMember(
        project_id=project_id,
        user_id=member.user_id
    )

    db.add(project_member)
    db.commit()
    db.refresh(project_member)

    return project_member
@router.get(
    "/{project_id}/members",
    response_model=List[ProjectMemberResponse]
)
def get_project_members(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    members = db.query(ProjectMember).filter(
        ProjectMember.project_id == project_id
    ).all()

    return members