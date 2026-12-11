from datetime import datetime
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func, case, extract
from app.models import Ticket, Category


def get_summary(
    db: Session,
    date_from: Optional[datetime],
    date_to: Optional[datetime],
) -> Dict[str, Any]:
    open_statuses = ("new", "in_progress")

    join_cond = (Ticket.category_id == Category.id) & Ticket.status.in_(open_statuses)
    q = (
        db.query(Category.name, func.count(Ticket.id))
        .outerjoin(Ticket, join_cond)
        .group_by(Category.name)
    )
    if date_from:
        q = q.filter((Ticket.created_at >= date_from) | (Ticket.id.is_(None)))
    if date_to:
        q = q.filter((Ticket.created_at <= date_to) | (Ticket.id.is_(None)))
    open_by_category = {name: int(cnt or 0) for name, cnt in q.all()}

    delta_hours = extract("epoch", Ticket.first_response_at - Ticket.created_at) / 3600.0
    overdue_expr = case((delta_hours > Category.reaction_norm_hours, 1), else_=0)
    row = (
        db.query(func.count(Ticket.id), func.coalesce(func.sum(overdue_expr), 0))
        .join(Category, Category.id == Ticket.category_id)
        .filter(Ticket.first_response_at.isnot(None))
        .one()
    )
    total_answered, overdue = int(row[0] or 0), int(row[1] or 0)

    
    overdue = int(row[1] or 0)

    overdue_ratio = (overdue / float(total_answered)) if total_answered else 0.0

    return {
        "open_by_category": open_by_category,
        "overdue_ratio": round(overdue_ratio, 4),
        "total_answered": total_answered,
        "overdue_count": overdue,
    }