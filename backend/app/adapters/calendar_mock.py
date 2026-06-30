"""Mock Google Calendar adapter — simulates a realistic calendar with existing events.

Provides the same interface as a real Google Calendar API adapter
so it can be swapped in production.
"""

from datetime import datetime, timedelta, time
from typing import List, Optional
from pydantic import BaseModel
import random


class CalendarEvent(BaseModel):
    """Represents a calendar event."""
    id: str
    title: str
    start: datetime
    end: datetime
    is_blocked_by_us: bool = False


class TimeSlot(BaseModel):
    """A free time slot in the calendar."""
    start: datetime
    end: datetime
    duration_minutes: int


class MockCalendarAdapter:
    """Simulates Google Calendar API interactions for local development."""

    def __init__(self):
        self._created_events: List[CalendarEvent] = []
        self._event_counter = 0

    def _generate_existing_events(self, start_date: datetime, end_date: datetime) -> List[CalendarEvent]:
        """Generate realistic pre-existing calendar events for the given date range."""
        events = []
        current = start_date.replace(hour=0, minute=0, second=0, microsecond=0)

        # Template events that repeat across days
        recurring_templates = [
            {"title": "Daily Standup", "hour": 9, "duration": 15},
            {"title": "Lunch Break", "hour": 12, "duration": 60},
        ]

        # One-off events scattered through the week
        oneoff_pool = [
            {"title": "Client Sync — Acme Corp", "duration": 45},
            {"title": "Product Roadmap Review", "duration": 60},
            {"title": "1:1 with Alex", "duration": 30},
            {"title": "Design Review", "duration": 45},
            {"title": "Investor Update Prep", "duration": 30},
            {"title": "Team Retrospective", "duration": 60},
            {"title": "Focus Time — Deep Work", "duration": 120},
            {"title": "Networking Coffee Chat", "duration": 30},
            {"title": "Sprint Planning", "duration": 90},
            {"title": "Demo Day Rehearsal", "duration": 45},
        ]

        event_id = 0
        while current < end_date:
            if current.weekday() < 5:  # Weekdays only
                # Add recurring events
                for template in recurring_templates:
                    event_start = current.replace(hour=template["hour"], minute=0)
                    event_end = event_start + timedelta(minutes=template["duration"])
                    events.append(CalendarEvent(
                        id=f"existing_{event_id}",
                        title=template["title"],
                        start=event_start,
                        end=event_end,
                    ))
                    event_id += 1

                # Add 1-3 random one-off events per day
                num_oneoffs = random.randint(1, 3)
                available_hours = [10, 11, 13, 14, 15, 16, 17]
                selected_hours = random.sample(available_hours, min(num_oneoffs, len(available_hours)))

                for hour in selected_hours:
                    template = random.choice(oneoff_pool)
                    minute = random.choice([0, 15, 30])
                    event_start = current.replace(hour=hour, minute=minute)
                    event_end = event_start + timedelta(minutes=template["duration"])
                    events.append(CalendarEvent(
                        id=f"existing_{event_id}",
                        title=template["title"],
                        start=event_start,
                        end=event_end,
                    ))
                    event_id += 1

            current += timedelta(days=1)

        return events

    async def get_busy_slots(
        self,
        start_date: datetime,
        end_date: datetime
    ) -> List[CalendarEvent]:
        """Get all calendar events (busy slots) in the date range."""
        existing = self._generate_existing_events(start_date, end_date)
        all_events = existing + self._created_events
        # Sort by start time
        all_events.sort(key=lambda e: e.start)
        return all_events

    async def get_free_slots(
        self,
        start_date: datetime,
        end_date: datetime,
        min_duration_minutes: int = 30
    ) -> List[TimeSlot]:
        """
        Calculate free time slots between busy events.

        Only returns slots during working hours (8am - 6pm) on weekdays.
        """
        busy = await self.get_busy_slots(start_date, end_date)
        free_slots: List[TimeSlot] = []

        current = start_date.replace(hour=0, minute=0, second=0, microsecond=0)

        while current < end_date:
            if current.weekday() < 5:  # Weekdays
                work_start = current.replace(hour=8, minute=0)
                work_end = current.replace(hour=18, minute=0)

                # Get busy events for this day
                day_events = [
                    e for e in busy
                    if e.start.date() == current.date()
                ]
                day_events.sort(key=lambda e: e.start)

                # Find gaps between events
                cursor = work_start
                for event in day_events:
                    if event.start > cursor and event.start <= work_end:
                        gap_minutes = int((event.start - cursor).total_seconds() / 60)
                        if gap_minutes >= min_duration_minutes:
                            free_slots.append(TimeSlot(
                                start=cursor,
                                end=event.start,
                                duration_minutes=gap_minutes,
                            ))
                    if event.end > cursor:
                        cursor = event.end

                # Check remaining time after last event
                if cursor < work_end:
                    gap_minutes = int((work_end - cursor).total_seconds() / 60)
                    if gap_minutes >= min_duration_minutes:
                        free_slots.append(TimeSlot(
                            start=cursor,
                            end=work_end,
                            duration_minutes=gap_minutes,
                        ))

            current += timedelta(days=1)

        return free_slots

    async def create_event(
        self,
        title: str,
        start: datetime,
        end: datetime,
        description: Optional[str] = None
    ) -> CalendarEvent:
        """Create a new calendar event (time block)."""
        self._event_counter += 1
        event = CalendarEvent(
            id=f"lifesaver_block_{self._event_counter}",
            title=f"🎯 {title}",
            start=start,
            end=end,
            is_blocked_by_us=True,
        )
        self._created_events.append(event)
        return event
