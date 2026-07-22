from sqlalchemy.orm import Session
from app.models import AuditLog


def log_audit(
    db: Session,
    entity_type: str,
    entity_id: int,
    field_name: str,
    old_value,
    new_value,
    changed_by: int,
):
    audit = AuditLog(
        entity_type=entity_type,
        entity_id=entity_id,
        field_name=field_name,
        old_value=str(old_value) if old_value is not None else None,
        new_value=str(new_value) if new_value is not None else None,
        changed_by=changed_by,
    )

    db.add(audit)
    db.commit()