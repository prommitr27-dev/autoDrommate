from sqlalchemy.orm import Session

from app.models import AuditLog, User


def audit(
    db: Session,
    actor: User,
    action: str,
    resident_id: int | None = None,
    room_id: int | None = None,
) -> None:
    """Append an audit event without secrets, tokens, paths, or image bytes."""
    db.add(
        AuditLog(actor_admin_id=actor.id, action=action, resident_id=resident_id, room_id=room_id)
    )
