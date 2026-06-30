"""Mock Gmail adapter — returns realistic fake emails with implicit deadlines.

This adapter simulates the Gmail API for local development. When ready for
production, swap this for a real Gmail API adapter with the same interface.
"""

from datetime import datetime, timedelta
from typing import List
from pydantic import BaseModel
import random


class EmailMessage(BaseModel):
    """Represents an email message from the inbox."""
    id: str
    from_address: str
    from_name: str
    subject: str
    body: str
    received_at: datetime
    is_read: bool = False


# Pool of realistic emails that contain implicit deadlines and commitments
_EMAIL_POOL: List[dict] = [
    {
        "from_name": "Sarah Chen",
        "from_address": "sarah.chen@acmecorp.com",
        "subject": "Q3 Revenue Proposal — Need by Thursday",
        "body": (
            "Hi,\n\n"
            "Hope you're doing well! I wanted to follow up on our conversation last week. "
            "The board has approved the budget for the Q3 initiative, and we'd love to move "
            "forward with your proposal.\n\n"
            "Could you send over the updated revenue projections and pricing breakdown by "
            "this Thursday? We have our leadership review on Friday morning and need to "
            "include your numbers.\n\n"
            "Let me know if you have any questions.\n\n"
            "Best,\nSarah"
        ),
        "task_hint": "email_reply",
        "deadline_days": 3,
        "duration_minutes": 45,
    },
    {
        "from_name": "Marcus Johnson",
        "from_address": "marcus@venturelab.io",
        "subject": "Partnership Deck for Monday Meeting",
        "body": (
            "Hey!\n\n"
            "Just a heads up — the partnership review meeting is scheduled for Monday at 2pm. "
            "I'll need the partnership deck with the updated metrics and case studies before then.\n\n"
            "Ideally, could you have it ready by Sunday evening so I can review it one more time? "
            "The key stakeholders from their side will be in attendance, so we want to make sure "
            "everything is polished.\n\n"
            "Key points to cover:\n"
            "- Integration timeline\n"
            "- Revenue share model\n"
            "- Technical architecture overview\n"
            "- Customer success stories\n\n"
            "Thanks!\nMarcus"
        ),
        "task_hint": "deliverable",
        "deadline_days": 5,
        "duration_minutes": 90,
    },
    {
        "from_name": "Invoice System",
        "from_address": "billing@freshbooks.com",
        "subject": "Invoice #4521 — Payment Due in 3 Days",
        "body": (
            "Dear Customer,\n\n"
            "This is a reminder that Invoice #4521 for $2,450.00 from CloudStack Services "
            "is due for payment in 3 days.\n\n"
            "Invoice Details:\n"
            "- Amount: $2,450.00\n"
            "- Due Date: 3 days from now\n"
            "- Vendor: CloudStack Services\n"
            "- Description: Monthly SaaS infrastructure fees\n\n"
            "Please process the payment to avoid any late fees.\n\n"
            "Thank you,\nFreshBooks Billing"
        ),
        "task_hint": "general",
        "deadline_days": 3,
        "duration_minutes": 15,
    },
    {
        "from_name": "David Park",
        "from_address": "david.park@clientsite.com",
        "subject": "Re: Project Milestone 2 Review",
        "body": (
            "Hi there,\n\n"
            "Thanks for delivering Milestone 1 on time — the team was really impressed. "
            "For Milestone 2, we're expecting the following deliverables by next Wednesday:\n\n"
            "1. Updated wireframes for the dashboard redesign\n"
            "2. API specification document\n"
            "3. Performance benchmark results\n\n"
            "Could we also schedule a 30-minute call on Tuesday to walk through the progress? "
            "Afternoon works best for us (EST timezone).\n\n"
            "Looking forward to it!\nDavid"
        ),
        "task_hint": "meeting_prep",
        "deadline_days": 6,
        "duration_minutes": 60,
    },
    {
        "from_name": "Lisa Nakamura",
        "from_address": "lisa@designstudio.co",
        "subject": "Brand Guidelines Feedback Needed",
        "body": (
            "Hi!\n\n"
            "I've attached the revised brand guidelines based on your feedback from last sprint. "
            "The design team needs your final sign-off by Friday so we can push the assets to "
            "production next week.\n\n"
            "Key changes made:\n"
            "- Updated color palette with the warmer tones you suggested\n"
            "- New icon set aligned with the minimalist direction\n"
            "- Revised typography scale\n"
            "- Updated component library preview\n\n"
            "Please review and let me know if any further adjustments are needed. "
            "A quick reply with your thoughts would be great!\n\n"
            "Cheers,\nLisa"
        ),
        "task_hint": "email_reply",
        "deadline_days": 4,
        "duration_minutes": 30,
    },
    {
        "from_name": "Alex Rivera",
        "from_address": "alex@startupfund.vc",
        "subject": "Due Diligence Materials Request",
        "body": (
            "Hello,\n\n"
            "Following our initial meeting, our investment committee would like to proceed "
            "with the due diligence process. We'll need the following documents within the "
            "next 5 business days:\n\n"
            "1. Last 12 months of financial statements\n"
            "2. Cap table\n"
            "3. Customer acquisition cost breakdown\n"
            "4. Product roadmap (next 18 months)\n"
            "5. Team org chart\n\n"
            "Please compile these and send them over in a shared folder. "
            "Happy to jump on a call if you have any questions about the process.\n\n"
            "Best regards,\nAlex Rivera\nPartner, StartupFund VC"
        ),
        "task_hint": "deliverable",
        "deadline_days": 7,
        "duration_minutes": 120,
    },
    {
        "from_name": "Priya Sharma",
        "from_address": "priya@techconf2025.com",
        "subject": "Speaker Confirmation — Slide Deck Due Next Tuesday",
        "body": (
            "Dear Speaker,\n\n"
            "Thank you for agreeing to speak at TechConf 2025! We're thrilled to have you.\n\n"
            "As a reminder, your slide deck for the session 'Building AI-First Products' "
            "is due by next Tuesday. Please submit it through our speaker portal.\n\n"
            "Session details:\n"
            "- Duration: 30 minutes (25 min talk + 5 min Q&A)\n"
            "- Audience: ~500 engineers and product managers\n"
            "- Format: 16:9 slides, PDF or PPTX\n\n"
            "We'll also need a brief bio update (2-3 sentences) if yours has changed.\n\n"
            "Looking forward to your talk!\n"
            "Priya Sharma\nConference Coordinator"
        ),
        "task_hint": "deliverable",
        "deadline_days": 5,
        "duration_minutes": 90,
    },
    {
        "from_name": "Jordan Wei",
        "from_address": "jordan.wei@megacloud.io",
        "subject": "Contract Renewal Discussion — Call This Week?",
        "body": (
            "Hey,\n\n"
            "Our annual contract is coming up for renewal at the end of the month. "
            "I'd love to hop on a quick call this week to discuss the terms for next year.\n\n"
            "A few things I'd like to cover:\n"
            "- Usage tiers and any volume discounts\n"
            "- SLA improvements we discussed last quarter\n"
            "- New features on the roadmap that might affect pricing\n\n"
            "Are you free Thursday or Friday afternoon? A 30-minute slot would be ideal.\n\n"
            "Thanks,\nJordan"
        ),
        "task_hint": "meeting_prep",
        "deadline_days": 4,
        "duration_minutes": 30,
    },
]


class MockGmailAdapter:
    """Simulates Gmail API interactions for local development."""

    def __init__(self):
        self._scan_count = 0

    async def get_unread_emails(self, max_results: int = 5) -> List[EmailMessage]:
        """
        Return a set of realistic mock emails.

        Each call returns a different random subset to simulate
        new emails arriving over time.
        """
        self._scan_count += 1
        now = datetime.utcnow()

        # Select a random subset of emails
        count = min(max_results, len(_EMAIL_POOL))
        selected = random.sample(_EMAIL_POOL, count)

        emails = []
        for i, template in enumerate(selected):
            received_offset = random.randint(1, 48)  # 1-48 hours ago
            email = EmailMessage(
                id=f"mock_email_{self._scan_count}_{i}_{random.randint(1000, 9999)}",
                from_name=template["from_name"],
                from_address=template["from_address"],
                subject=template["subject"],
                body=template["body"],
                received_at=now - timedelta(hours=received_offset),
                is_read=False,
            )
            emails.append(email)

        return emails

    async def mark_as_read(self, email_id: str) -> bool:
        """Mock: mark an email as read."""
        return True
