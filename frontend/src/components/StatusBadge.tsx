import type { TaskStatus } from "@/lib/types";

const STATUS_CONFIG: Record<
  TaskStatus,
  { label: string; color: string; bgColor: string; pulse: boolean; icon: string }
> = {
  pending: {
    label: "Pending",
    color: "text-warning",
    bgColor: "bg-warning-bg",
    pulse: false,
    icon: "⏳",
  },
  scheduled: {
    label: "Scheduled",
    color: "text-info",
    bgColor: "bg-info-bg",
    pulse: false,
    icon: "📅",
  },
  pre_executed: {
    label: "AI Ready",
    color: "text-accent-light",
    bgColor: "bg-[hsla(250,90%,65%,0.12)]",
    pulse: true,
    icon: "✨",
  },
  in_progress: {
    label: "In Progress",
    color: "text-success",
    bgColor: "bg-success-bg",
    pulse: true,
    icon: "🔥",
  },
  completed: {
    label: "Completed",
    color: "text-success",
    bgColor: "bg-success-bg",
    pulse: false,
    icon: "✅",
  },
  dismissed: {
    label: "Dismissed",
    color: "text-text-muted",
    bgColor: "bg-white/[0.04]",
    pulse: false,
    icon: "⊘",
  },
};

interface StatusBadgeProps {
  status: TaskStatus;
  size?: "sm" | "md";
}

export function StatusBadge({ status, size = "sm" }: StatusBadgeProps) {
  const config = STATUS_CONFIG[status];

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full font-medium transition-all
        ${config.bgColor} ${config.color}
        ${size === "sm" ? "px-2.5 py-0.5 text-[11px]" : "px-3 py-1 text-xs"}
        ${config.pulse ? "animate-pulse-glow" : ""}
      `}
    >
      <span className="text-[10px]">{config.icon}</span>
      {config.label}
    </span>
  );
}
