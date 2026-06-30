/**
 * Backend API client — typed fetch wrapper for the FastAPI backend.
 */

import type {
  Task,
  TaskListResponse,
  TaskUpdate,
  TaskStatus,
  IngestResponse,
} from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function apiFetch<T>(
  path: string,
  options?: RequestInit
): Promise<T> {
  const url = `${API_BASE}${path}`;
  const res = await fetch(url, {
    headers: {
      "Content-Type": "application/json",
      ...options?.headers,
    },
    ...options,
  });

  if (!res.ok) {
    const error = await res.text();
    throw new Error(`API Error (${res.status}): ${error}`);
  }

  return res.json();
}

/** Get the currently active task for the handoff screen. */
export async function getActiveTask(): Promise<Task | null> {
  try {
    return await apiFetch<Task | null>("/api/v1/tasks/active");
  } catch {
    return null;
  }
}

/** List tasks with optional status filter. */
export async function getTasks(status?: TaskStatus): Promise<TaskListResponse> {
  const params = status ? `?status=${status}` : "";
  return apiFetch<TaskListResponse>(`/api/v1/tasks${params}`);
}

/** Get a single task by ID. */
export async function getTask(id: number): Promise<Task> {
  return apiFetch<Task>(`/api/v1/tasks/${id}`);
}

/** Update a task (edit content, change status, etc). */
export async function updateTask(
  id: number,
  data: TaskUpdate
): Promise<Task> {
  return apiFetch<Task>(`/api/v1/tasks/${id}`, {
    method: "PUT",
    body: JSON.stringify(data),
  });
}

/** Trigger the full ingestion pipeline manually. */
export async function triggerIngestion(): Promise<IngestResponse> {
  return apiFetch<IngestResponse>("/api/v1/tasks/ingest", {
    method: "POST",
  });
}

/** Trigger pre-execution for a specific task. */
export async function triggerPreExecution(
  taskId: number
): Promise<{ status: string; message: string; task: Task }> {
  return apiFetch("/api/v1/tasks/" + taskId + "/pre-execute", {
    method: "POST",
  });
}

/** Health check. */
export async function healthCheck(): Promise<{
  status: string;
  service: string;
  version: string;
  llm_provider: string;
}> {
  return apiFetch("/api/health");
}
