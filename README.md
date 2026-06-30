# The Last-Minute Life Saver

> An AI-powered productivity MVP for solo entrepreneurs that auto-schedules tasks and pre-executes the first 20% of your work.

## Architecture

```
┌─────────────────┐     ┌─────────────────┐
│  Next.js 14     │────▶│  FastAPI         │
│  Frontend       │ API │  Backend         │
│  localhost:3000  │     │  localhost:8000  │
└─────────────────┘     └────────┬────────┘
                                 │
                    ┌────────────┼────────────┐
                    ▼            ▼            ▼
              Gmail Mock   Calendar Mock   LLM Provider
              (Swappable)  (Swappable)    (OpenAI/Gemini/Mock)
                    │            │            │
                    └────────────┼────────────┘
                                 ▼
                           SQLite DB
```

## Quick Start

### Backend
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
pnpm dev
```

Visit [http://localhost:3000](http://localhost:3000)

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/v1/tasks` | List all tasks |
| GET | `/api/v1/tasks/active` | Get active task |
| GET | `/api/v1/tasks/{id}` | Get single task |
| PUT | `/api/v1/tasks/{id}` | Update task |
| POST | `/api/v1/tasks/ingest` | Trigger pipeline |
| POST | `/api/v1/tasks/{id}/pre-execute` | Pre-execute task |

## Tech Stack

- **Frontend**: Next.js 14, React, TypeScript, Tailwind CSS
- **Backend**: Python, FastAPI, SQLAlchemy, APScheduler
- **Database**: SQLite (swappable to Supabase/PostgreSQL)
- **AI**: OpenAI GPT-4o / Google Gemini / Mock fallback
