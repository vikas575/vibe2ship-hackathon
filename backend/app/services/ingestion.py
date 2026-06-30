"""Ingestion service — scans inbox and extracts tasks using LLM.

This is the first stage of the pipeline: it fetches emails from the
Gmail adapter and uses the LLM to extract actionable tasks with
deadlines, durations, and context.
"""

import json
import logging
from datetime import datetime, timedelta
from typing import List

from app.adapters.gmail_mock import MockGmailAdapter, EmailMessage
from app.adapters.llm_provider import llm_provider
from app.models.task import TaskType
from app.schemas.task import TaskCreate

logger = logging.getLogger(__name__)

# Map LLM output task types to our enum
TASK_TYPE_MAP = {
    "email_reply": TaskType.EMAIL_REPLY,
    "meeting_prep": TaskType.MEETING_PREP,
    "deliverable": TaskType.DELIVERABLE,
    "follow_up": TaskType.FOLLOW_UP,
    "general": TaskType.GENERAL,
}

gmail_adapter = MockGmailAdapter()


async def scan_inbox() -> List[EmailMessage]:
    """Fetch unread emails from the inbox."""
    logger.info("Scanning inbox for new emails...")
    emails = await gmail_adapter.get_unread_emails(max_results=5)
    logger.info(f"Found {len(emails)} unread emails")
    return emails


async def extract_tasks_from_emails(emails: List[EmailMessage]) -> List[TaskCreate]:
    """
    Use the LLM to extract actionable tasks from a batch of emails.

    The LLM analyzes each email for:
    - Implicit or explicit deadlines
    - Required actions / commitments
    - Estimated effort to complete
    - Task classification (reply, deliverable, meeting prep, etc.)
    """
    if not emails:
        return []

    tasks: List[TaskCreate] = []

    for email in emails:
        prompt = f"""Analyze the following email and extract any actionable tasks, deadlines, or commitments.

From: {email.from_name} <{email.from_address}>
Subject: {email.subject}
Date: {email.received_at.strftime('%Y-%m-%d %H:%M')}

Body:
{email.body}

---

Extract tasks as a JSON array. For each task include:
- "title": Brief, actionable task title (max 100 chars)
- "description": What needs to be done (2-3 sentences)
- "task_type": One of "email_reply", "meeting_prep", "deliverable", "follow_up", "general"
- "deadline_offset_days": Days from now until the deadline (integer)
- "estimated_duration_minutes": How long this task will take (integer, 15-180)
- "ai_confidence": How confident you are this is a real task (0.0-1.0)

If no actionable task is found, return an empty array [].
Respond with ONLY valid JSON, no other text."""

        result = await llm_provider.generate_structured(
            prompt=prompt,
            system_message="You are an expert task extraction AI. You identify deadlines, commitments, and actionable items from business emails. Always respond with valid JSON.",
        )

        # Handle both list and single-object responses
        task_data_list = result if isinstance(result, list) else [result] if result else []

        for task_data in task_data_list:
            if not task_data or not task_data.get("title"):
                continue

            deadline_offset = task_data.get("deadline_offset_days", 3)
            deadline = datetime.utcnow() + timedelta(days=deadline_offset)

            task_type_str = task_data.get("task_type", "general")
            task_type = TASK_TYPE_MAP.get(task_type_str, TaskType.GENERAL)

            task = TaskCreate(
                title=task_data.get("title", f"Review: {email.subject}"),
                description=task_data.get("description", f"Action required based on email from {email.from_name}"),
                task_type=task_type,
                deadline=deadline,
                estimated_duration_minutes=task_data.get("estimated_duration_minutes", 30),
                source_email_id=email.id,
                source_email_from=f"{email.from_name} <{email.from_address}>",
                source_email_subject=email.subject,
                ai_confidence=task_data.get("ai_confidence", 0.85),
            )
            tasks.append(task)

        # Mark email as processed
        await gmail_adapter.mark_as_read(email.id)

    logger.info(f"Extracted {len(tasks)} tasks from {len(emails)} emails")
    return tasks
