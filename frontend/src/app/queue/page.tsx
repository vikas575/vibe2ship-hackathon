"use client";

import { useEffect, useState, useCallback } from "react";
import type { Task, TaskStatus } from "@/lib/types";
import { getTasks, triggerIngestion } from "@/lib/api";
import { QueueList } from "@/components/QueueList";
import { useToast } from "@/components/Toast";

const STATUS_TABS: { label: string; value: TaskStatus | "all" }[] = [
  { label: "All", value: "all" },
  { label: "Scheduled", value: "scheduled" },
  { label: "AI Ready", value: "pre_executed" },
  { label: "In Progress", value: "in_progress" },
  { label: "Completed", value: "completed" },
];

export default function QueuePage() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [activeTab, setActiveTab] = useState<TaskStatus | "all">("all");
  const [loading, setLoading] = useState(true);
  const [ingesting, setIngesting] = useState(false);
  const { toast } = useToast();

  const fetchTasks = useCallback(async () => {
    try {
      const filter = activeTab === "all" ? undefined : activeTab;
      const response = await getTasks(filter);
      setTasks(response.tasks);
    } catch {
      // Silently handle
    } finally {
      setLoading(false);
    }
  }, [activeTab]);

  useEffect(() => {
    fetchTasks();
  }, [fetchTasks]);

  const handleIngest = async () => {
    setIngesting(true);
    try {
      const result = await triggerIngestion();
      toast(`Found ${result.summary.tasks_extracted} new tasks from ${result.summary.emails_scanned} emails`);
      await fetchTasks();
    } catch {
      toast("Inbox scan failed", "error");
    }
    setIngesting(false);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between animate-fade-in">
        <div>
          <h1 className="text-2xl font-bold text-text-primary mb-1">Task Queue</h1>
          <p className="text-sm text-text-secondary">
            All your upcoming tasks and their calendar slots.
          </p>
        </div>
        <button
          onClick={handleIngest}
          disabled={ingesting}
          id="queue-scan-inbox-btn"
          className="flex items-center gap-2 px-4 py-2.5 text-sm font-medium
            bg-gradient-to-r from-accent to-[hsl(200,85%,55%)]
            text-white rounded-xl transition-all duration-300
            hover:shadow-[0_4px_20px_hsla(250,90%,65%,0.3)]
            disabled:opacity-50 transform hover:scale-[1.02]"
        >
          <svg
            width="16" height="16" viewBox="0 0 16 16" fill="none"
            className={ingesting ? "animate-[spin-slow_1s_linear_infinite]" : ""}
          >
            <path d="M14 8A6 6 0 1 1 8 2" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" />
          </svg>
          {ingesting ? "Scanning..." : "Scan Inbox"}
        </button>
      </div>

      {/* Status filter tabs */}
      <div className="flex items-center gap-1 p-1 bg-bg-secondary rounded-xl border border-border animate-fade-in">
        {STATUS_TABS.map((tab) => (
          <button
            key={tab.value}
            onClick={() => {
              setActiveTab(tab.value);
              setLoading(true);
            }}
            id={`tab-${tab.value}`}
            className={`px-4 py-2 text-xs font-medium rounded-lg transition-all duration-200
              ${
                activeTab === tab.value
                  ? "bg-accent/15 text-accent-light shadow-[inset_0_0_0_1px_hsla(250,80%,65%,0.2)]"
                  : "text-text-muted hover:text-text-secondary hover:bg-white/[0.04]"
              }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Stats bar */}
      {!loading && (
        <div className="flex items-center gap-6 animate-fade-in">
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-accent/50" />
            <span className="text-xs text-text-muted">
              <span className="font-semibold text-text-secondary">{tasks.length}</span> tasks
            </span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-success/50" />
            <span className="text-xs text-text-muted">
              <span className="font-semibold text-text-secondary">
                {tasks.filter((t) => t.status === "pre_executed").length}
              </span>{" "}
              AI ready
            </span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-warning/50" />
            <span className="text-xs text-text-muted">
              <span className="font-semibold text-text-secondary">
                {tasks.filter((t) => t.status === "scheduled").length}
              </span>{" "}
              scheduled
            </span>
          </div>
        </div>
      )}

      {/* Task list */}
      {loading ? (
        <div className="flex items-center justify-center py-20">
          <div className="flex flex-col items-center gap-4 animate-fade-in">
            <div className="w-10 h-10 rounded-xl bg-accent/15 flex items-center justify-center animate-pulse-glow">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" className="animate-[spin-slow_3s_linear_infinite]">
                <path d="M12 2v4M12 18v4M4.93 4.93l2.83 2.83M16.24 16.24l2.83 2.83M2 12h4M18 12h4" stroke="currentColor" strokeWidth="2" strokeLinecap="round" className="text-accent" />
              </svg>
            </div>
            <p className="text-sm text-text-muted">Loading queue...</p>
          </div>
        </div>
      ) : (
        <QueueList tasks={tasks} />
      )}
    </div>
  );
}
