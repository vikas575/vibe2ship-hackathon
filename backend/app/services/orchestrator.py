"""Orchestrator service — chains the full pipeline: ingest → schedule → pre-execute.

Provides high-level functions that coordinate the three stages of the
Life Saver pipeline, called by the APScheduler cron jobs and API endpoints.
"""

import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.task import Task, TaskStatus
from app.schemas.task import TaskCreate
from app.services.ingestion import scan_inbox, extract_tasks_from_emails
from app.services.scheduler import schedule_pending_tasks
from app.services.pre_execution import run_pre_execution_sweep

logger = logging.getLogger(__name__)


async def save_tasks_to_db(tasks: list[TaskCreate], db: AsyncSession) -> list[Task]:
    """Persist extracted tasks to the database, deduplicating by email subject."""
    from sqlalchemy import select

    saved = []
    for task_data in tasks:
        # Deduplicate: skip if a task from the same email subject already exists
        if task_data.source_email_subject:
            existing = await db.execute(
                select(Task).where(
                    Task.source_email_subject == task_data.source_email_subject
                ).limit(1)
            )
            if existing.scalar_one_or_none():
                logger.debug(f"Skipping duplicate task for subject: {task_data.source_email_subject}")
                continue

        task = Task(
            title=task_data.title,
            description=task_data.description,
            task_type=task_data.task_type,
            deadline=task_data.deadline,
            estimated_duration_minutes=task_data.estimated_duration_minutes,
            source_email_id=task_data.source_email_id,
            source_email_from=task_data.source_email_from,
            source_email_subject=task_data.source_email_subject,
            ai_confidence=task_data.ai_confidence,
            status=TaskStatus.PENDING,
        )
        db.add(task)
        saved.append(task)

    if saved:
        await db.commit()
        for task in saved:
            await db.refresh(task)

    return saved


async def run_full_pipeline(db: AsyncSession) -> dict:
    """
    Execute the complete ingestion pipeline:
    1. Scan inbox for new emails
    2. Extract tasks using LLM
    3. Save tasks to database
    4. Schedule pending tasks on calendar
    5. Pre-execute upcoming tasks

    Returns a summary of actions taken.
    """
    logger.info("=== Starting full pipeline run ===")

    # Stage 1: Inbox scan
    emails = await scan_inbox()

    # Stage 2: Task extraction
    extracted_tasks = await extract_tasks_from_emails(emails)

    # Stage 3: Save to DB
    saved_tasks = await save_tasks_to_db(extracted_tasks, db)

    # Stage 4: Schedule
    scheduled_count = await schedule_pending_tasks(db)

    # Stage 5: Pre-execute
    pre_executed_count = await run_pre_execution_sweep(db)

    summary = {
        "emails_scanned": len(emails),
        "tasks_extracted": len(extracted_tasks),
        "tasks_saved": len(saved_tasks),
        "tasks_scheduled": scheduled_count,
        "tasks_pre_executed": pre_executed_count,
    }

    logger.info(f"=== Pipeline complete: {summary} ===")
    return summary
