"""Task SQLAlchemy model — the central data entity."""

import enum
from datetime import datetime
from sqlalchemy import Column, String, Integer, Text, DateTime, Enum, Float
from sqlalchemy.sql import func

from app.core.database import Base


class TaskStatus(str, enum.Enum):
    """Lifecycle status of a task."""
    PENDING = "pending"
    SCHEDULED = "scheduled"
    PRE_EXECUTED = "pre_executed"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    DISMISSED = "dismissed"


class TaskType(str, enum.Enum):
    """Type of task inferred from the source."""
    EMAIL_REPLY = "email_reply"
    MEETING_PREP = "meeting_prep"
    DELIVERABLE = "deliverable"
    FOLLOW_UP = "follow_up"
    GENERAL = "general"


class Task(Base):
    """Core task model representing an AI-extracted and scheduled work item."""

    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(255), default="default_user", nullable=False)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    task_type = Column(Enum(TaskType), default=TaskType.GENERAL, nullable=False)
    source_email_id = Column(String(255), nullable=True)
    source_email_from = Column(String(255), nullable=True)
    source_email_subject = Column(String(500), nullable=True)
    deadline = Column(DateTime, nullable=True)
    estimated_duration_minutes = Column(Integer, default=30, nullable=False)
    scheduled_start = Column(DateTime, nullable=True)
    scheduled_end = Column(DateTime, nullable=True)
    status = Column(Enum(TaskStatus), default=TaskStatus.PENDING, nullable=False)
    pre_executed_content = Column(Text, nullable=True)
    context = Column(Text, nullable=True)
    ai_confidence = Column(Float, default=0.85, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self):
        return f"<Task(id={self.id}, title='{self.title}', status='{self.status}')>"
