"""Scheduler service — finds free calendar slots and blocks time for tasks.

This is the second stage of the pipeline: it takes pending tasks,
queries the calendar for availability, and creates time blocks.
"""

import logging
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from app.adapters.calendar_mock import MockCalendarAdapter, TimeSlot
from app.models.task import Task, TaskStatus

logger = logging.getLogger(__name__)

calendar_adapter = MockCalendarAdapter()


async def find_optimal_slot(
    task: Task,
    look_ahead_days: int = 7,
) -> Optional[TimeSlot]:
    """
    Find the best available calendar slot for a task.

    Strategy:
    - Look at free slots within the next `look_ahead_days` days
    - Find the earliest slot that fits the estimated duration
    - Ensure the slot is before the deadline (with at least 1 hour buffer)
    - Prefer morning slots for focused work, afternoon for meetings
    """
    now = datetime.utcnow()
    start_date = now
    end_date = now + timedelta(days=look_ahead_days)

    # If task has a deadline, don't look beyond it
    if task.deadline and task.deadline < end_date:
        end_date = task.deadline - timedelta(hours=1)  # 1hr buffer before deadline

    if end_date <= start_date:
        logger.warning(f"Task '{task.title}' deadline is too soon to schedule")
        return None

    free_slots = await calendar_adapter.get_free_slots(
        start_date=start_date,
        end_date=end_date,
        min_duration_minutes=task.estimated_duration_minutes,
    )

    if not free_slots:
        logger.warning(f"No free slots found for task '{task.title}'")
        return None

    # Filter slots that can fit the task
    valid_slots = [
        slot for slot in free_slots
        if slot.duration_minutes >= task.estimated_duration_minutes
    ]

    if not valid_slots:
        logger.warning(f"No slots long enough for task '{task.title}' ({task.estimated_duration_minutes} min)")
        return None

    # Pick the earliest valid slot
    best_slot = valid_slots[0]
    logger.info(f"Found optimal slot for '{task.title}': {best_slot.start} - {best_slot.end}")

    return best_slot


async def schedule_task(task: Task, db: AsyncSession) -> bool:
    """
    Schedule a single task by finding a slot and creating a calendar block.

    Returns True if successfully scheduled, False otherwise.
    """
    slot = await find_optimal_slot(task)
    if not slot:
        return False

    # Calculate the actual block within the slot
    block_start = slot.start
    block_end = block_start + timedelta(minutes=task.estimated_duration_minutes)

    # Create the calendar event
    event = await calendar_adapter.create_event(
        title=task.title,
        start=block_start,
        end=block_end,
        description=f"Auto-scheduled by Life Saver | {task.task_type.value}",
    )

    # Update the task in the database
    await db.execute(
        update(Task)
        .where(Task.id == task.id)
        .values(
            scheduled_start=block_start,
            scheduled_end=block_end,
            status=TaskStatus.SCHEDULED,
        )
    )
    await db.commit()

    logger.info(f"Scheduled task '{task.title}' for {block_start} - {block_end}")
    return True


async def schedule_pending_tasks(db: AsyncSession) -> int:
    """
    Find all pending tasks and attempt to schedule them.

    Returns the number of tasks successfully scheduled.
    """
    result = await db.execute(
        select(Task).where(Task.status == TaskStatus.PENDING)
    )
    pending_tasks = result.scalars().all()

    if not pending_tasks:
        logger.info("No pending tasks to schedule")
        return 0

    scheduled_count = 0
    for task in pending_tasks:
        success = await schedule_task(task, db)
        if success:
            scheduled_count += 1

    logger.info(f"Scheduled {scheduled_count}/{len(pending_tasks)} pending tasks")
    return scheduled_count
