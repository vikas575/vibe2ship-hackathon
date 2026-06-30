import type { Task } from "@/lib/types";

interface CalendarSlotProps {
  task: Task;
  compact?: boolean;
}

function formatTime(dateStr: string | null): string {
  if (!dateStr) return "--:--";
  const d = new Date(dateStr);
  return d.toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit", hour12: true });
}

function formatDate(dateStr: string | null): string {
  if (!dateStr) return "";
  const d = new Date(dateStr);
  const today = new Date();
  const tomorrow = new Date(today);
  tomorrow.setDate(tomorrow.getDate() + 1);

  if (d.toDateString() === today.toDateString()) return "Today";
  if (d.toDateString() === tomorrow.toDateString()) return "Tomorrow";
  return d.toLocaleDateString("en-US", { weekday: "short", month: "short", day: "numeric" });
}

function getProgress(start: string | null, end: string | null): number {
  if (!start || !end) return 0;
  const now = Date.now();
  const s = new Date(start).getTime();
  const e = new Date(end).getTime();
  if (now < s) return 0;
  if (now > e) return 100;
  return Math.round(((now - s) / (e - s)) * 100);
}

export function CalendarSlot({ task, compact = false }: CalendarSlotProps) {
  const progress = getProgress(task.scheduled_start, task.scheduled_end);
  const isActive = progress > 0 && progress < 100;

  if (compact) {
    return (
      <div className="flex items-center gap-2 text-[11px] text-text-muted">
        <svg width="12" height="12" viewBox="0 0 12 12" fill="none" className="text-accent/60">
          <rect x="1" y="2" width="10" height="9" rx="2" stroke="currentColor" strokeWidth="1" />
          <path d="M4 1v2M8 1v2M1 5h10" stroke="currentColor" strokeWidth="1" strokeLinecap="round" />
        </svg>
        <span>{formatDate(task.scheduled_start)}</span>
        <span className="text-text-muted/50">•</span>
        <span>{formatTime(task.scheduled_start)} – {formatTime(task.scheduled_end)}</span>
      </div>
    );
  }

  return (
    <div className="rounded-xl bg-bg-input border border-border p-3">
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center gap-2">
          <div className={`w-2 h-2 rounded-full ${isActive ? "bg-success animate-breathe" : "bg-accent/40"}`} />
          <span className="text-xs font-medium text-text-secondary">
            {formatDate(task.scheduled_start)}
          </span>
        </div>
        <span className="text-xs text-text-muted">
          {task.estimated_duration_minutes} min
        </span>
      </div>

      <div className="flex items-center gap-3 mb-2">
        <span className="text-sm font-semibold text-text-primary tabular-nums">
          {formatTime(task.scheduled_start)}
        </span>
        <div className="flex-1 h-[2px] bg-border rounded-full relative overflow-hidden">
          <div
            className={`absolute inset-y-0 left-0 rounded-full transition-all duration-1000 ${
              isActive ? "bg-success" : "bg-accent/40"
            }`}
            style={{ width: `${progress}%` }}
          />
        </div>
        <span className="text-sm font-semibold text-text-primary tabular-nums">
          {formatTime(task.scheduled_end)}
        </span>
      </div>

      {isActive && (
        <div className="text-[10px] text-success font-medium uppercase tracking-widest">
          ● Currently Active
        </div>
      )}
    </div>
  );
}
