import type { Task } from "@/lib/types";
import { StatusBadge } from "./StatusBadge";
import { CalendarSlot } from "./CalendarSlot";

const TYPE_ICONS: Record<string, string> = {
  email_reply: "✉️",
  meeting_prep: "🎯",
  deliverable: "📄",
  follow_up: "🔄",
  general: "📋",
};

const TYPE_LABELS: Record<string, string> = {
  email_reply: "Email Reply",
  meeting_prep: "Meeting Prep",
  deliverable: "Deliverable",
  follow_up: "Follow Up",
  general: "General",
};

interface TaskCardProps {
  task: Task;
  index?: number;
  variant?: "default" | "compact";
}

function getTimeUntil(dateStr: string | null): string {
  if (!dateStr) return "";
  const diff = new Date(dateStr).getTime() - Date.now();
  if (diff < 0) return "Overdue";
  const hours = Math.floor(diff / (1000 * 60 * 60));
  const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
  if (hours > 24) return `${Math.floor(hours / 24)}d ${hours % 24}h`;
  if (hours > 0) return `${hours}h ${minutes}m`;
  return `${minutes}m`;
}

function getConfidenceColor(confidence: number): string {
  if (confidence >= 0.85) return "text-success";
  if (confidence >= 0.7) return "text-warning";
  return "text-danger";
}

export function TaskCard({ task, index = 0, variant = "default" }: TaskCardProps) {
  const timeUntil = getTimeUntil(task.scheduled_start);

  if (variant === "compact") {
    return (
      <div
        className={`glass-card p-4 animate-slide-up stagger-${Math.min(index + 1, 8)} cursor-default`}
        id={`task-card-${task.id}`}
      >
        <div className="flex items-start justify-between gap-3">
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 mb-1">
              <span className="text-base">{TYPE_ICONS[task.task_type] || "📋"}</span>
              <h3 className="text-sm font-semibold text-text-primary truncate">{task.title}</h3>
            </div>
            <CalendarSlot task={task} compact />
          </div>
          <div className="flex flex-col items-end gap-1.5 shrink-0">
            <StatusBadge status={task.status} />
            {timeUntil && (
              <span className="text-[10px] font-medium text-text-muted tabular-nums">
                {timeUntil}
              </span>
            )}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div
      className={`glass-card glow-border p-5 animate-slide-up stagger-${Math.min(index + 1, 8)}`}
      id={`task-card-${task.id}`}
    >
      {/* Header */}
      <div className="flex items-start justify-between gap-3 mb-3">
        <div className="flex items-center gap-2.5">
          <span className="text-xl">{TYPE_ICONS[task.task_type] || "📋"}</span>
          <div>
            <h3 className="text-base font-semibold text-text-primary">{task.title}</h3>
            <span className="text-[11px] text-text-muted font-medium">
              {TYPE_LABELS[task.task_type] || "Task"}
            </span>
          </div>
        </div>
        <StatusBadge status={task.status} size="md" />
      </div>

      {/* Description */}
      {task.description && (
        <p className="text-sm text-text-secondary leading-relaxed mb-3 line-clamp-2">
          {task.description}
        </p>
      )}

      {/* Source */}
      {task.source_email_from && (
        <div className="flex items-center gap-2 mb-3 text-[11px] text-text-muted">
          <svg width="12" height="12" viewBox="0 0 12 12" fill="none" className="text-accent/50">
            <rect x="1" y="3" width="10" height="7" rx="1.5" stroke="currentColor" strokeWidth="1" />
            <path d="M1 4.5L6 7.5L11 4.5" stroke="currentColor" strokeWidth="1" />
          </svg>
          <span>From {task.source_email_from}</span>
        </div>
      )}

      {/* Calendar Slot */}
      {task.scheduled_start && (
        <div className="mb-3">
          <CalendarSlot task={task} />
        </div>
      )}

      {/* Footer */}
      <div className="flex items-center justify-between pt-3 border-t border-border">
        <div className="flex items-center gap-3">
          {/* AI Confidence */}
          <div className="flex items-center gap-1.5">
            <div className="w-4 h-4 rounded-full bg-accent/15 flex items-center justify-center">
              <svg width="8" height="8" viewBox="0 0 8 8" fill="none">
                <path d="M4 0l1.24 2.51L8 3.12l-2 1.95.47 2.75L4 6.57l-2.47 1.25.47-2.75-2-1.95 2.76-.61L4 0z" fill="currentColor" className="text-accent" />
              </svg>
            </div>
            <span className={`text-[11px] font-semibold tabular-nums ${getConfidenceColor(task.ai_confidence)}`}>
              {Math.round(task.ai_confidence * 100)}%
            </span>
          </div>

          {/* Duration */}
          <span className="text-[11px] text-text-muted">
            {task.estimated_duration_minutes} min
          </span>
        </div>

        {/* Time until */}
        {timeUntil && (
          <span className={`text-xs font-semibold tabular-nums ${timeUntil === "Overdue" ? "text-danger" : "text-text-secondary"}`}>
            {timeUntil === "Overdue" ? "⚠ Overdue" : `Starts in ${timeUntil}`}
          </span>
        )}
      </div>
    </div>
  );
}
