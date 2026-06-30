"""Pydantic schemas for Task API request/response validation."""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field

from app.models.task import TaskStatus, TaskType


class TaskBase(BaseModel):
    """Shared task fields."""
    title: str = Field(..., min_length=1, max_length=500)
    description: Optional[str] = None
    task_type: TaskType = TaskType.GENERAL
    deadline: Optional[datetime] = None
    estimated_duration_minutes: int = Field(default=30, ge=5, le=480)
    context: Optional[str] = None


class TaskCreate(TaskBase):
    """Schema for creating a new task (from ingestion)."""
    source_email_id: Optional[str] = None
    source_email_from: Optional[str] = None
    source_email_subject: Optional[str] = None
    ai_confidence: float = Field(default=0.85, ge=0.0, le=1.0)


class TaskUpdate(BaseModel):
    """Schema for updating a task (user edits)."""
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    pre_executed_content: Optional[str] = None
    scheduled_start: Optional[datetime] = None
    scheduled_end: Optional[datetime] = None


class TaskResponse(BaseModel):
    """Full task response returned by the API."""
    id: int
    user_id: str
    title: str
    description: Optional[str]
    task_type: TaskType
    source_email_id: Optional[str]
    source_email_from: Optional[str]
    source_email_subject: Optional[str]
    deadline: Optional[datetime]
    estimated_duration_minutes: int
    scheduled_start: Optional[datetime]
    scheduled_end: Optional[datetime]
    status: TaskStatus
    pre_executed_content: Optional[str]
    context: Optional[str]
    ai_confidence: float
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TaskListResponse(BaseModel):
    """Paginated list of tasks."""
    tasks: List[TaskResponse]
    total: int
