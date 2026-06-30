# Deployment Guide

This guide provides instructions on how to deploy the "Last-Minute Life Saver" MVP to a production environment.

## Option 1: Docker Compose (Recommended for VPS)

The easiest way to run the entire stack (Frontend + Backend) on a single Virtual Private Server (e.g., DigitalOcean, AWS EC2, or Hetzner) is using Docker Compose.

1. Install Docker and Docker Compose on your server.
2. Clone this repository to your server.
3. Start the application:
   ```bash
   docker compose up -d --build
   ```
4. The frontend will be available at `http://<your-server-ip>:3000` and the backend API at `http://<your-server-ip>:8000`.

*Note: For a true production deployment, you should configure a reverse proxy like Nginx or Traefik to handle SSL/TLS (HTTPS) and route traffic to the respective ports.*

## Option 2: Split Hosting (Vercel + Render/Railway)

A modern, highly scalable approach is to host the frontend on a CDN/Serverless platform and the backend on a specialized app platform.

### Frontend (Vercel)

1. Push your code to a GitHub repository.
2. Sign in to [Vercel](https://vercel.com/) and create a new project.
3. Import your GitHub repository.
4. Set the "Root Directory" to `frontend`.
5. Under Environment Variables, add:
   - `NEXT_PUBLIC_API_URL`: Your production backend URL (e.g., `https://api.lifesaver.com`)
6. Click **Deploy**.

### Backend (Render / Railway)

1. Sign in to [Render](https://render.com/) or [Railway](https://railway.app/).
2. Create a new "Web Service".
3. Connect your GitHub repository.
4. Set the Root Directory to `backend`.
5. Set the Environment to `Docker` (they will automatically detect the `Dockerfile`).
6. Add the following Environment Variables:
   - `CORS_ORIGINS`: Your Vercel frontend URL (e.g., `https://lifesaver.vercel.app`)
   - `LLM_PROVIDER`: `mock` (or `openai` / `gemini` if you have API keys)
   - `OPENAI_API_KEY`: (If using OpenAI)
   - `GOOGLE_API_KEY`: (If using Gemini)
7. Click **Deploy**.

*Important note regarding the Database*:
The MVP uses SQLite (`lifesaver.db`). On platforms like Render or Railway, the local file system is ephemeral, meaning your database will reset on every deploy or restart.
For persistent data, you must either:
- Mount a persistent disk volume to `/app` where `lifesaver.db` is stored.
- Change the `DATABASE_URL` environment variable to point to a managed PostgreSQL database (e.g., Supabase, Neon). SQLAlchemy supports PostgreSQL out of the box with `asyncpg`.
