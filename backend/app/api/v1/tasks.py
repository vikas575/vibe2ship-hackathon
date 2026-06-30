"""Task CRUD API endpoints."""

from typing import Optional
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update

from app.core.database import get_db
from app.models.task import Task, TaskStatus
from app.schemas.task import TaskResponse, TaskListResponse, TaskUpdate
from app.services.orchestrator import run_full_pipeline
from app.services.pre_execution import pre_execute_task

router = APIRouter(prefix="/api/v1/tasks", tags=["tasks"])


@router.get("", response_model=TaskListResponse)
async def list_tasks(
    status: Optional[TaskStatus] = Query(None, description="Filter by task status"),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    """List all tasks with optional status filter."""
    query = select(Task)
    count_query = select(func.count(Task.id))

    if status:
        query = query.where(Task.status == status)
        count_query = count_query.where(Task.status == status)

    query = query.order_by(Task.scheduled_start.asc().nulls_last(), Task.deadline.asc().nulls_last())
    query = query.limit(limit).offset(offset)

    result = await db.execute(query)
    tasks = result.scalars().all()

    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0

    return TaskListResponse(
        tasks=[TaskResponse.model_validate(t) for t in tasks],
        total=total,
    )


@router.get("/active", response_model=Optional[TaskResponse])
async def get_active_task(db: AsyncSession = Depends(get_db)):
    """
    Get the currently active time-blocked task.

    Returns the task that is:
    1. Status is PRE_EXECUTED or SCHEDULED
    2. Scheduled start is closest to now
    3. Preferring tasks with pre-executed content
    """
    now = datetime.utcnow()

    # First try: find a pre-executed task closest to now
    result = await db.execute(
        select(Task)
        .where(
            Task.status.in_([TaskStatus.PRE_EXECUTED, TaskStatus.SCHEDULED, TaskStatus.IN_PROGRESS]),
        )
        .order_by(
            # Prefer pre-executed tasks
            (Task.status == TaskStatus.PRE_EXECUTED).desc(),
            # Then by closest scheduled start
            Task.scheduled_start.asc().nulls_last(),
        )
        .limit(1)
    )
    task = result.scalar_one_or_none()

    if task is None:
        return None

    return TaskResponse.model_validate(task)


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(task_id: int, db: AsyncSession = Depends(get_db)):
    """Get a single task by ID."""
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()

    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")

    return TaskResponse.model_validate(task)


@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: int,
    task_update: TaskUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update a task (edit content, change status, reschedule)."""
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()

    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")

    update_data = task_update.model_dump(exclude_unset=True)
    if update_data:
        await db.execute(
            update(Task).where(Task.id == task_id).values(**update_data)
        )
        await db.commit()
        await db.refresh(task)

    return TaskResponse.model_validate(task)


@router.post("/ingest")
async def trigger_ingestion(db: AsyncSession = Depends(get_db)):
    """Manually trigger the full ingestion pipeline."""
    summary = await run_full_pipeline(db)
    return {
        "status": "success",
        "message": "Pipeline executed successfully",
        "summary": summary,
    }


@router.post("/{task_id}/pre-execute")
async def trigger_pre_execution(task_id: int, db: AsyncSession = Depends(get_db)):
    """Manually trigger pre-execution for a specific task."""
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()

    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")

    success = await pre_execute_task(task, db)

    if not success:
        raise HTTPException(status_code=500, detail="Pre-execution failed")

    await db.refresh(task)
    return {
        "status": "success",
        "message": f"Pre-executed task: {task.title}",
        "task": TaskResponse.model_validate(task),
    }
