# The Last-Minute Life Saver — Product & Technical Blueprint

## A. Product Requirements Document (PRD)

**Target Audience:** Solo Entrepreneurs & Freelancers.

**Core Value Proposition:** An AI executive assistant that doesn't just remind you of tasks, but automatically schedules them and completes the first 20% of the work.

### MVP Features

1. **OAuth Integration:** Secure connection to Google Workspace (Calendar, Gmail).
2. **Autonomous Task Ingestion:** Background cron job that scans emails/messages for implicit deadlines and converts them to tasks.
3. **Dynamic Time Blocking:** Algorithm that finds empty slots in Google Calendar and injects the task based on duration estimates.
4. **Pre-Execution Engine:** LLM pipeline that drafts emails, generates outlines, or formats data before the blocked calendar time arrives.
5. **Contextual Handoff Dashboard:** A minimal web interface where users review and finalize AI-prepared tasks.

---

## B. Technical Requirements Document (TRD) & Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 14 (App Router), React, TypeScript |
| Styling | Tailwind CSS (premium dark mode, micro-animations) |
| Backend / Agent Orchestration | Python with FastAPI |
| Database & Auth | Supabase (PostgreSQL, Row Level Security, Google OAuth) |
| AI Processing | LangChain for agent reasoning, OpenAI GPT-4o or Google Gemini 1.5 Pro |
| Background Jobs | Celery + Redis (or Inngest/Trigger.dev) |

---

## C. Architecture & Workflow

1. **Ingestion Layer:** Python backend polls Gmail API every hour for unread messages containing commitments or deadlines.
2. **Processing Layer:** LLM extracts Task Name, Deadline, Estimated Duration, and Required Context.
3. **Scheduling Layer:** Backend queries Google Calendar API for free/busy slots, blocks a slot before the deadline, and saves the task to Supabase.
4. **Execution Layer:** 30 minutes before the block, the LLM generates a draft/outline and stores it in the Supabase task record.
5. **Client Layer:** Next.js frontend fetches the active task and presents the pre-executed work to the user.

---

## D. UI/UX Specifications

**Aesthetics:** Premium, highly polished dark mode. Avoid generic colors; use HSL-tailored palettes with subtle gradients and crisp typography (e.g., Inter or Outfit).

### Core Views

- **The Handoff Screen:** The main dashboard. Shows only the currently active time-blocked task with the AI's pre-work ready for editing.
- **The Queue:** A secondary view showing upcoming tasks and their automatically assigned calendar slots.
- **Integrations:** A simple settings page for connecting Google APIs.

---

## E. Deployment & Cost Analysis

| Component | Service Provider | Estimated MVP Monthly Cost |
|---|---|---|
| Frontend Hosting | Vercel | Free Tier |
| Backend API | Render / Railway | $5 - $10 |
| Database & Auth | Supabase | Free Tier |
| AI API Usage | OpenAI / Anthropic / Google | $10 - $20 (Usage based) |
| Background Jobs | Inngest / Trigger.dev | Free Tier |
| **Total Estimated** | | **$15 - $30 / month** |
