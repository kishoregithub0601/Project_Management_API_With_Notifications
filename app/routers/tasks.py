from typing import List

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Project, ProjectMember, Task, User
from app.schemas import (
    TaskCreate,
    TaskResponse,
    TaskUpdate,
    TaskStatusUpdate
)
from app.dependencies import get_current_user
from app.utils.role_checker import RoleChecker
from app.utils.notification_helper import create_notification
from app.utils.activity_logger import log_activity
from app.utils.audit_logger import log_audit

router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"]
)

admin_manager = RoleChecker(["Admin", "Manager"])
@router.post(
    "/",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED
)
def create_task(
    task: TaskCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_manager)
):
    project = db.query(Project).filter(
        Project.id == task.project_id
    ).first()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    user = db.query(User).filter(
        User.id == task.assigned_to
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assigned user not found"
        )

    member = db.query(ProjectMember).filter(
        ProjectMember.project_id == task.project_id,
        ProjectMember.user_id == task.assigned_to
    ).first()

    if not member:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is not a member of this project"
        )

    new_task = Task(
        title=task.title,
        description=task.description,
        status=task.status,
        priority=task.priority,
        due_date=task.due_date,
        assigned_to=task.assigned_to,
        project_id=task.project_id
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    log_activity(
        db=db,
        user_id=current_user.id,
        action="TASK_CREATED",
        entity_type="Task",
        entity_id=new_task.id,
        description=f"Task '{new_task.title}' created"
    )

    background_tasks.add_task(
        create_notification,
        db,
        new_task.assigned_to,
        "New Task Assigned",
        f"You have been assigned the task '{new_task.title}'."
)

    return new_task
@router.get(
    "/",
    response_model=List[TaskResponse]
)
def get_all_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    tasks = db.query(Task).all()
    return tasks
@router.get(
    "/{task_id}",
    response_model=TaskResponse
)
def get_task_by_id(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = db.query(Task).filter(
        Task.id == task_id
    ).first()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    return task
@router.put(
    "/{task_id}",
    response_model=TaskResponse
)
def update_task(
    task_id: int,
    task: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_manager)
):
    existing_task = db.query(Task).filter(
        Task.id == task_id
    ).first()

    if not existing_task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    old_assigned_to = existing_task.assigned_to
    if task.assigned_to is not None:
        user = db.query(User).filter(
            User.id == task.assigned_to
        ).first()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Assigned user not found"
            )

        member = db.query(ProjectMember).filter(
            ProjectMember.project_id == existing_task.project_id,
            ProjectMember.user_id == task.assigned_to
        ).first()

        if not member:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User is not a member of this project"
            )

        existing_task.assigned_to = task.assigned_to

    if task.title is not None:
        existing_task.title = task.title

    if task.description is not None:
        existing_task.description = task.description

    if task.status is not None:
        existing_task.status = task.status

    if task.priority is not None:
        existing_task.priority = task.priority
    old_due_date = existing_task.due_date

    if task.due_date is not None:
        existing_task.due_date = task.due_date

    db.commit()
    db.refresh(existing_task)
    # Task Reassigned
    if old_assigned_to != existing_task.assigned_to:

        log_activity(
            db=db,
            user_id=current_user.id,
            action="TASK_REASSIGNED",
            entity_type="Task",
            entity_id=existing_task.id,
            description=f"Task '{existing_task.title}' reassigned"
        )

        log_audit(
            db=db,
            entity_type="Task",
            entity_id=existing_task.id,
            field_name="assigned_to",
            old_value=old_assigned_to,
            new_value=existing_task.assigned_to,
            changed_by=current_user.id
        )

        create_notification(
            db=db,
            user_id=existing_task.assigned_to,
            title="Task Reassigned",
            message=f"You have been assigned task '{existing_task.title}'."
        )
    # Task Deadline Updated
    if old_due_date != existing_task.due_date:

        log_activity(
            db=db,
            user_id=current_user.id,
            action="TASK_DEADLINE_UPDATED",
            entity_type="Task",
            entity_id=existing_task.id,
            description=f"Deadline updated for task '{existing_task.title}'"
        )

        log_audit(
            db=db,
            entity_type="Task",
            entity_id=existing_task.id,
            field_name="due_date",
            old_value=old_due_date,
            new_value=existing_task.due_date,
            changed_by=current_user.id
        )

        create_notification(
            db=db,
            user_id=existing_task.assigned_to,
            title="Task Deadline Updated",
            message=f"Deadline for task '{existing_task.title}' has been updated."
        )
        # Task Completed
    if existing_task.status.lower() == "completed":

        log_activity(
            db=db,
            user_id=current_user.id,
            action="TASK_COMPLETED",
            entity_type="Task",
            entity_id=existing_task.id,
            description=f"Task '{existing_task.title}' marked as completed"
        )

        create_notification(
            db=db,
            user_id=existing_task.assigned_to,
            title="Task Completed",
            message=f"Task '{existing_task.title}' has been marked as completed."
        )
    return existing_task
@router.delete(
    "/{task_id}",
    status_code=status.HTTP_200_OK
)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_manager)
):
    task = db.query(Task).filter(
        Task.id == task_id
    ).first()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    db.delete(task)
    db.commit()

    return {
        "message": "Task deleted successfully"
    }
@router.patch(
    "/{task_id}/status",
    response_model=TaskResponse
)
def update_task_status(
    task_id: int,
    task_status: TaskStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = db.query(Task).filter(
        Task.id == task_id
    ).first()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    # Member can update only their own assigned task
    if current_user.role == "Member":
        if task.assigned_to != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can update only your assigned tasks"
            )
    old_status = task.status
    task.status = task_status.status

    db.commit()
    db.refresh(task)
    log_audit(
        db=db,
        entity_type="Task",
        entity_id=task.id,
        field_name="status",
        old_value=old_status,
        new_value=task.status,
        changed_by=current_user.id
)
    return task