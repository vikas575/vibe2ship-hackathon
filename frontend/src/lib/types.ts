/**
 * Shared TypeScript types matching backend Pydantic schemas.
 */

export type TaskStatus =
  | "pending"
  | "scheduled"
  | "pre_executed"
  | "in_progress"
  | "completed"
  | "dismissed";

export type TaskType =
  | "email_reply"
  | "meeting_prep"
  | "deliverable"
  | "follow_up"
  | "general";

export interface Task {
  id: number;
  user_id: string;
  title: string;
  description: string | null;
  task_type: TaskType;
  source_email_id: string | null;
  source_email_from: string | null;
  source_email_subject: string | null;
  deadline: string | null;
  estimated_duration_minutes: number;
  scheduled_start: string | null;
  scheduled_end: string | null;
  status: TaskStatus;
  pre_executed_content: string | null;
  context: string | null;
  ai_confidence: number;
  created_at: string;
  updated_at: string;
}

export interface TaskListResponse {
  tasks: Task[];
  total: number;
}

export interface TaskUpdate {
  title?: string;
  description?: string;
  status?: TaskStatus;
  pre_executed_content?: string;
  scheduled_start?: string;
  scheduled_end?: string;
}

export interface PipelineSummary {
  emails_scanned: number;
  tasks_extracted: number;
  tasks_saved: number;
  tasks_scheduled: number;
  tasks_pre_executed: number;
}

export interface IngestResponse {
  status: string;
  message: string;
  summary: PipelineSummary;
}
