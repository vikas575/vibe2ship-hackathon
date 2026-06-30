"use client";

import { useEffect, useState, useCallback } from "react";
import Link from "next/link";
import type { Task } from "@/lib/types";
import { getActiveTask, getTasks, updateTask, triggerIngestion } from "@/lib/api";
import { TaskCard } from "@/components/TaskCard";
import { HandoffEditor } from "@/components/HandoffEditor";
import { useToast } from "@/components/Toast";

export default function DashboardPage() {
  const [activeTask, setActiveTask] = useState<Task | null>(null);
  const [recentTasks, setRecentTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [ingesting, setIngesting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const { toast } = useToast();

  const fetchData = useCallback(async () => {
    try {
      const [active, queue] = await Promise.all([
        getActiveTask(),
        getTasks(),
      ]);
      setActiveTask(active);
      // Show remaining tasks (excluding the active one) as upcoming
      const remaining = active
        ? queue.tasks.filter((t) => t.id !== active.id).slice(0, 4)
        : queue.tasks.slice(0, 4);
      setRecentTasks(remaining);
      setError(null);
    } catch {
      setError("Could not connect to backend. Make sure the API is running on port 8000.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 30000);
    return () => clearInterval(interval);
  }, [fetchData]);

  const handleSave = async (content: string) => {
    if (!activeTask) return;
    await updateTask(activeTask.id, { pre_executed_content: content });
    toast("Content saved successfully");
    await fetchData();
  };

  const handleStatusChange = async (status: "completed" | "dismissed" | "in_progress") => {
    if (!activeTask) return;
    await updateTask(activeTask.id, { status });
    const labels = { completed: "completed", dismissed: "dismissed", in_progress: "started" };
    toast(`Task ${labels[status]}!`, status === "dismissed" ? "info" : "success");
    await fetchData();
  };

  const handleIngest = async () => {
    setIngesting(true);
    try {
      const result = await triggerIngestion();
      toast(`Scanned ${result.summary.emails_scanned} emails — ${result.summary.tasks_extracted} new tasks found`);
      await fetchData();
    } catch {
      toast("Inbox scan failed — is the backend running?", "error");
    }
    setIngesting(false);
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="flex flex-col items-center gap-4 animate-fade-in">
          <div className="w-12 h-12 rounded-2xl bg-accent/15 flex items-center justify-center animate-pulse-glow">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" className="animate-[spin-slow_3s_linear_infinite]">
              <path d="M12 2v4M12 18v4M4.93 4.93l2.83 2.83M16.24 16.24l2.83 2.83M2 12h4M18 12h4M4.93 19.07l2.83-2.83M16.24 7.76l2.83-2.83" stroke="currentColor" strokeWidth="2" strokeLinecap="round" className="text-accent" />
            </svg>
          </div>
          <p className="text-sm text-text-muted">Loading your tasks...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-start justify-between animate-fade-in">
        <div>
          <h1 className="text-2xl font-bold text-text-primary mb-1">
            Good {getGreeting()}, Vikas
          </h1>
          <p className="text-sm text-text-secondary">
            {activeTask
              ? "Your AI has prepared something for you."
              : "All clear — no urgent tasks right now."}
          </p>
        </div>
        <button
          onClick={handleIngest}
          disabled={ingesting}
          id="scan-inbox-btn"
          className="flex items-center gap-2 px-4 py-2.5 text-sm font-medium
            bg-white/[0.04] hover:bg-white/[0.08] text-text-secondary hover:text-text-primary
            rounded-xl border border-border hover:border-accent/30
            transition-all duration-200 disabled:opacity-50"
        >
          <svg
            width="16" height="16" viewBox="0 0 16 16" fill="none"
            className={`shrink-0 ${ingesting ? "animate-[spin-slow_1s_linear_infinite]" : ""}`}
          >
            <path d="M14 8A6 6 0 1 1 8 2" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" />
          </svg>
          {ingesting ? "Scanning..." : "Scan Inbox"}
        </button>
      </div>

      {/* Error banner */}
      {error && (
        <div className="glass-card p-4 border-warning/30 animate-slide-up" role="alert">
          <div className="flex items-center gap-3">
            <span className="text-xl shrink-0">⚠️</span>
            <div>
              <p className="text-sm font-medium text-warning">{error}</p>
              <p className="text-xs text-text-muted mt-0.5">
                Run: <code className="text-accent font-mono text-[11px]">cd backend &amp;&amp; uvicorn app.main:app --reload</code>
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Active Task — Handoff Screen */}
      {activeTask ? (
        <div className="animate-slide-up">
          <div className="glass-card p-6 glow-accent">
            {/* Task header */}
            <div className="flex items-start justify-between mb-4">
              <div className="flex items-center gap-3 min-w-0">
                <div className="w-10 h-10 rounded-xl bg-accent/15 flex items-center justify-center shrink-0">
                  <span className="text-xl">
                    {activeTask.task_type === "email_reply" ? "✉️" :
                     activeTask.task_type === "meeting_prep" ? "🎯" :
                     activeTask.task_type === "deliverable" ? "📄" :
                     activeTask.task_type === "follow_up" ? "🔄" : "📋"}
                  </span>
                </div>
                <div className="min-w-0">
                  <h2 className="text-lg font-bold text-text-primary truncate">{activeTask.title}</h2>
                  <p className="text-xs text-text-muted truncate">
                    {activeTask.source_email_from && `From ${activeTask.source_email_from}`}
                  </p>
                </div>
              </div>
              <div className="flex flex-col items-end gap-2 shrink-0 ml-3">
                <span className="px-3 py-1 text-xs font-semibold text-accent bg-accent/12 rounded-full animate-pulse-glow whitespace-nowrap">
                  ✨ AI Ready
                </span>
                <span className="text-xs text-text-muted tabular-nums">
                  {Math.round(activeTask.ai_confidence * 100)}% confidence
                </span>
              </div>
            </div>

            {activeTask.description && (
              <p className="text-sm text-text-secondary leading-relaxed mb-4">
                {activeTask.description}
              </p>
            )}

            {/* Calendar slot */}
            {activeTask.scheduled_start && (
              <div className="mb-5 p-3 rounded-xl bg-bg-primary/50 border border-border">
                <div className="flex items-center gap-2 text-xs text-text-muted mb-1">
                  <svg width="12" height="12" viewBox="0 0 12 12" fill="none" className="text-accent/60 shrink-0">
                    <rect x="1" y="2" width="10" height="9" rx="2" stroke="currentColor" strokeWidth="1" />
                    <path d="M4 1v2M8 1v2M1 5h10" stroke="currentColor" strokeWidth="1" strokeLinecap="round" />
                  </svg>
                  Scheduled Time Block
                </div>
                <div className="flex items-center gap-2 flex-wrap">
                  <span className="text-sm font-semibold text-text-primary tabular-nums">
                    {new Date(activeTask.scheduled_start).toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit", hour12: true })}
                  </span>
                  <span className="text-text-muted">→</span>
                  <span className="text-sm font-semibold text-text-primary tabular-nums">
                    {activeTask.scheduled_end && new Date(activeTask.scheduled_end).toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit", hour12: true })}
                  </span>
                  <span className="text-xs text-text-muted ml-1">
                    ({activeTask.estimated_duration_minutes} min)
                  </span>
                </div>
              </div>
            )}

            {/* Handoff editor */}
            <HandoffEditor
              task={activeTask}
              onSave={handleSave}
              onStatusChange={handleStatusChange}
            />
          </div>
        </div>
      ) : (
        /* All-clear state */
        <div className="glass-card p-12 flex flex-col items-center justify-center animate-scale-in">
          <div className="w-20 h-20 rounded-3xl bg-success/10 flex items-center justify-center mb-6 animate-float">
            <span className="text-4xl">🌟</span>
          </div>
          <h2 className="text-xl font-bold text-text-primary mb-2">All Clear</h2>
          <p className="text-sm text-text-secondary text-center max-w-md mb-6">
            No urgent tasks need your attention right now. Your AI assistant is
            continuously scanning your inbox and calendar for new commitments.
          </p>
          <button
            onClick={handleIngest}
            disabled={ingesting}
            id="scan-inbox-empty-btn"
            className="px-6 py-3 text-sm font-semibold text-white
              bg-gradient-to-r from-accent to-[hsl(200,85%,55%)]
              rounded-xl transition-all duration-300 transform hover:scale-[1.02]
              shadow-[0_4px_20px_hsla(250,90%,65%,0.3)]
              hover:shadow-[0_6px_30px_hsla(250,90%,65%,0.4)]
              disabled:opacity-50"
          >
            {ingesting ? "Scanning..." : "🔍 Scan Inbox Now"}
          </button>
        </div>
      )}

      {/* Recent / upcoming tasks */}
      {recentTasks.length > 0 && (
        <div className="animate-slide-up stagger-3">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-sm font-bold text-text-muted uppercase tracking-widest">
              Upcoming Tasks
            </h2>
            <Link
              href="/queue"
              className="text-xs text-accent hover:text-accent-light transition-colors font-medium"
            >
              View all →
            </Link>
          </div>
          <div className="grid gap-3 sm:grid-cols-2">
            {recentTasks.map((task, i) => (
              <TaskCard key={task.id} task={task} index={i} variant="compact" />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function getGreeting(): string {
  const hour = new Date().getHours();
  if (hour < 12) return "morning";
  if (hour < 17) return "afternoon";
  return "evening";
}
