from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.models import ActivityLog
from app.schemas import ActivityLogResponse
from datetime import date
from sqlalchemy import func

router = APIRouter(
    prefix="/activities",
    tags=["Activities"]
)


@router.get("/", response_model=list[ActivityLogResponse])
def get_all_activities(
    action: Optional[str] = Query(None),
    activity_date: Optional[date] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(ActivityLog)

    if action:
        query = query.filter(ActivityLog.action == action)

    if activity_date:
        query = query.filter(
        func.date(ActivityLog.created_at) == activity_date
    )

    return query.order_by(ActivityLog.created_at.desc()).all()


@router.get("/user/{user_id}", response_model=list[ActivityLogResponse])
def get_user_activities(user_id: int, db: Session = Depends(get_db)):
    return (
        db.query(ActivityLog)
        .filter(ActivityLog.user_id == user_id)
        .order_by(ActivityLog.created_at.desc())
        .all()
    )


@router.get("/project/{project_id}", response_model=list[ActivityLogResponse])
def get_project_activities(project_id: int, db: Session = Depends(get_db)):
    return (
        db.query(ActivityLog)
        .filter(
            ActivityLog.entity_type == "Project",
            ActivityLog.entity_id == project_id
        )
        .order_by(ActivityLog.created_at.desc())
        .all()
    )