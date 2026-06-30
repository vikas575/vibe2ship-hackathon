"""Pre-execution engine — generates drafts and outlines before scheduled time blocks.

This is the third stage of the pipeline: it takes scheduled tasks and
generates the first 20% of the work using the LLM, so users can
review and finalize AI-prepared content.
"""

import logging
from datetime import datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from app.adapters.llm_provider import llm_provider
from app.models.task import Task, TaskStatus, TaskType

logger = logging.getLogger(__name__)


def _build_pre_execution_prompt(task: Task) -> tuple[str, str]:
    """
    Build the appropriate LLM prompt based on task type and context.

    Returns (prompt, system_message) tuple.
    """
    context_section = ""
    if task.context:
        context_section = f"\nAdditional Context:\n{task.context}\n"
    if task.source_email_subject:
        context_section += f"\nOriginal Email Subject: {task.source_email_subject}\n"
    if task.source_email_from:
        context_section += f"From: {task.source_email_from}\n"

    if task.task_type == TaskType.EMAIL_REPLY:
        system_msg = (
            "You are an expert business communication assistant. "
            "Draft professional, concise email replies that are warm but efficient. "
            "Use the user's context to personalize the response."
        )
        prompt = (
            f"Draft a professional email reply for the following task:\n\n"
            f"Task: {task.title}\n"
            f"Description: {task.description}\n"
            f"{context_section}\n"
            f"Write a complete, ready-to-send email reply. Include a subject line. "
            f"Be professional but warm. Address specific points mentioned in the context."
        )

    elif task.task_type == TaskType.MEETING_PREP:
        system_msg = (
            "You are an expert meeting preparation assistant. "
            "Create comprehensive, well-structured meeting prep documents "
            "with agendas, talking points, and key data to reference."
        )
        prompt = (
            f"Prepare meeting notes for the following:\n\n"
            f"Task: {task.title}\n"
            f"Description: {task.description}\n"
            f"Estimated Duration: {task.estimated_duration_minutes} minutes\n"
            f"{context_section}\n"
            f"Create a complete meeting prep document with:\n"
            f"1. Agenda with time allocations\n"
            f"2. Key talking points\n"
            f"3. Questions to raise\n"
            f"4. Data points to reference\n"
            f"5. Desired outcomes"
        )

    elif task.task_type == TaskType.DELIVERABLE:
        system_msg = (
            "You are an expert content strategist and document architect. "
            "Create detailed, well-organized document outlines and first drafts "
            "that give the user a strong starting point."
        )
        prompt = (
            f"Create a detailed outline and first draft for:\n\n"
            f"Task: {task.title}\n"
            f"Description: {task.description}\n"
            f"{context_section}\n"
            f"Produce a comprehensive document outline with:\n"
            f"1. Executive summary (draft)\n"
            f"2. Section headers with bullet points for each\n"
            f"3. Key data points or figures to include (placeholder values)\n"
            f"4. Conclusion/recommendations section\n"
            f"Make it detailed enough that the user only needs to fill in specifics."
        )

    else:
        # FOLLOW_UP or GENERAL
        system_msg = (
            "You are a productivity-focused AI assistant. "
            "Create actionable, well-structured plans that break down "
            "complex tasks into manageable steps."
        )
        prompt = (
            f"Create an action plan for the following task:\n\n"
            f"Task: {task.title}\n"
            f"Description: {task.description}\n"
            f"Estimated Duration: {task.estimated_duration_minutes} minutes\n"
            f"Deadline: {task.deadline.strftime('%Y-%m-%d %H:%M') if task.deadline else 'Not specified'}\n"
            f"{context_section}\n"
            f"Create a detailed action plan with:\n"
            f"1. Step-by-step breakdown\n"
            f"2. Time estimates for each step\n"
            f"3. Resources needed\n"
            f"4. Potential blockers and mitigations\n"
            f"5. Definition of done"
        )

    return prompt, system_msg


async def pre_execute_task(task: Task, db: AsyncSession) -> bool:
    """
    Generate pre-executed content for a single task.

    The LLM creates a first draft / outline / plan based on the task type.
    This content is stored in the task record for user review.
    """
    if task.pre_executed_content:
        logger.info(f"Task '{task.title}' already has pre-executed content, skipping")
        return True

    prompt, system_msg = _build_pre_execution_prompt(task)

    try:
        content = await llm_provider.generate(
            prompt=prompt,
            system_message=system_msg,
            temperature=0.7,
            max_tokens=2000,
        )

        if not content:
            logger.warning(f"Empty response from LLM for task '{task.title}'")
            return False

        # Update the task with pre-executed content
        await db.execute(
            update(Task)
            .where(Task.id == task.id)
            .values(
                pre_executed_content=content,
                status=TaskStatus.PRE_EXECUTED,
            )
        )
        await db.commit()

        logger.info(f"Pre-executed task '{task.title}' ({len(content)} chars generated)")
        return True

    except Exception as e:
        logger.error(f"Pre-execution failed for task '{task.title}': {e}")
        return False


async def run_pre_execution_sweep(db: AsyncSession) -> int:
    """
    Find scheduled tasks starting within 30 minutes and pre-execute them.

    Also pre-executes any scheduled tasks that don't have content yet,
    regardless of timing (for demo/MVP purposes).
    """
    now = datetime.utcnow()
    window = now + timedelta(minutes=30)

    # Get tasks that are scheduled but not yet pre-executed
    result = await db.execute(
        select(Task).where(
            Task.status == TaskStatus.SCHEDULED,
            Task.pre_executed_content.is_(None),
        )
    )
    tasks = result.scalars().all()

    if not tasks:
        logger.info("No tasks need pre-execution")
        return 0

    executed_count = 0
    for task in tasks:
        success = await pre_execute_task(task, db)
        if success:
            executed_count += 1

    logger.info(f"Pre-executed {executed_count}/{len(tasks)} tasks")
    return executed_count
