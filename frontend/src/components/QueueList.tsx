import type { Task } from "@/lib/types";
import { TaskCard } from "./TaskCard";

interface QueueListProps {
  tasks: Task[];
}

function groupByDate(tasks: Task[]): Record<string, Task[]> {
  const groups: Record<string, Task[]> = {};
  const today = new Date();
  const tomorrow = new Date(today);
  tomorrow.setDate(tomorrow.getDate() + 1);

  for (const task of tasks) {
    const dateStr = task.scheduled_start || task.deadline || task.created_at;
    const d = new Date(dateStr);
    let label: string;

    if (d.toDateString() === today.toDateString()) {
      label = "Today";
    } else if (d.toDateString() === tomorrow.toDateString()) {
      label = "Tomorrow";
    } else {
      label = d.toLocaleDateString("en-US", {
        weekday: "long",
        month: "short",
        day: "numeric",
      });
    }

    if (!groups[label]) groups[label] = [];
    groups[label].push(task);
  }

  return groups;
}

export function QueueList({ tasks }: QueueListProps) {
  if (tasks.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-20 animate-fade-in">
        <div className="w-16 h-16 rounded-2xl bg-bg-card flex items-center justify-center mb-4 animate-float">
          <span className="text-3xl">📭</span>
        </div>
        <h3 className="text-lg font-semibold text-text-primary mb-1">Queue is Empty</h3>
        <p className="text-sm text-text-muted text-center max-w-xs">
          No tasks in the queue. Trigger an inbox scan to discover new tasks from your email.
        </p>
      </div>
    );
  }

  const grouped = groupByDate(tasks);

  return (
    <div className="space-y-6">
      {Object.entries(grouped).map(([dateLabel, dateTasks]) => (
        <div key={dateLabel} className="animate-fade-in">
          {/* Sticky date header */}
          <div className="flex items-center gap-3 mb-3 sticky top-0 z-10 py-2 bg-bg-primary/80 backdrop-blur-sm">
            <div className="w-2 h-2 rounded-full bg-accent/50" />
            <h3 className="text-xs font-bold text-text-muted uppercase tracking-widest">
              {dateLabel}
            </h3>
            <div className="flex-1 h-px bg-border" />
            <span className="text-[10px] text-text-muted font-medium">
              {dateTasks.length} task{dateTasks.length !== 1 ? "s" : ""}
            </span>
          </div>

          {/* Tasks for this date */}
          <div className="space-y-3 pl-3 border-l border-border/50">
            {dateTasks.map((task, i) => (
              <div key={task.id} className="relative">
                {/* Timeline dot */}
                <div className="absolute -left-[17px] top-5 w-2 h-2 rounded-full bg-border" />
                <TaskCard task={task} index={i} variant="compact" />
              </div>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}
