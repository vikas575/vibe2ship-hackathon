"use client";

import { useState } from "react";

interface Integration {
  id: string;
  name: string;
  description: string;
  icon: string;
  status: "connected" | "disconnected" | "coming_soon";
  lastSync?: string;
  itemsProcessed?: number;
}

const INTEGRATIONS: Integration[] = [
  {
    id: "gmail",
    name: "Gmail",
    description: "Scan your inbox for tasks, deadlines, and commitments. The AI automatically extracts actionable items.",
    icon: "✉️",
    status: "connected",
    lastSync: new Date(Date.now() - 30 * 60 * 1000).toISOString(),
    itemsProcessed: 47,
  },
  {
    id: "calendar",
    name: "Google Calendar",
    description: "Automatically find free slots and block time for your tasks. Smart scheduling based on your availability.",
    icon: "📅",
    status: "connected",
    lastSync: new Date(Date.now() - 15 * 60 * 1000).toISOString(),
    itemsProcessed: 12,
  },
  {
    id: "slack",
    name: "Slack",
    description: "Scan channels and DMs for action items and commitments made in conversations.",
    icon: "💬",
    status: "coming_soon",
  },
  {
    id: "notion",
    name: "Notion",
    description: "Sync task databases and project pages. Auto-update task status as you work.",
    icon: "📓",
    status: "coming_soon",
  },
];

function formatTimeAgo(dateStr: string): string {
  const diff = Date.now() - new Date(dateStr).getTime();
  const minutes = Math.floor(diff / (1000 * 60));
  if (minutes < 1) return "Just now";
  if (minutes < 60) return `${minutes}m ago`;
  const hours = Math.floor(minutes / 60);
  return `${hours}h ago`;
}

export default function IntegrationsPage() {
  const [llmProvider, setLlmProvider] = useState("mock");
  const [scanFrequency, setScanFrequency] = useState("60");

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="animate-fade-in">
        <h1 className="text-2xl font-bold text-text-primary mb-1">Integrations</h1>
        <p className="text-sm text-text-secondary">
          Connect your tools to let the AI scan for tasks and commitments.
        </p>
      </div>

      {/* Integration cards */}
      <div className="grid gap-4 sm:grid-cols-2">
        {INTEGRATIONS.map((integration, i) => (
          <div
            key={integration.id}
            id={`integration-${integration.id}`}
            className={`glass-card p-5 animate-slide-up stagger-${i + 1} ${
              integration.status === "coming_soon" ? "opacity-60" : ""
            }`}
          >
            <div className="flex items-start justify-between mb-3">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-xl bg-bg-input border border-border flex items-center justify-center">
                  <span className="text-xl">{integration.icon}</span>
                </div>
                <div>
                  <h3 className="text-sm font-semibold text-text-primary">{integration.name}</h3>
                  <StatusIndicator status={integration.status} />
                </div>
              </div>
            </div>

            <p className="text-xs text-text-secondary leading-relaxed mb-4">
              {integration.description}
            </p>

            {/* Connected stats */}
            {integration.status === "connected" && (
              <div className="flex items-center gap-4 mb-4 text-[11px] text-text-muted">
                {integration.lastSync && (
                  <span>Last sync: {formatTimeAgo(integration.lastSync)}</span>
                )}
                {integration.itemsProcessed !== undefined && (
                  <span>{integration.itemsProcessed} items processed</span>
                )}
              </div>
            )}

            {/* Action button */}
            {integration.status === "connected" ? (
              <button
                className="w-full px-4 py-2 text-xs font-medium text-success bg-success-bg
                  rounded-lg border border-success/20 cursor-default"
              >
                ✓ Connected (Mock Data)
              </button>
            ) : integration.status === "coming_soon" ? (
              <button
                className="w-full px-4 py-2 text-xs font-medium text-text-muted bg-white/[0.04]
                  rounded-lg border border-border cursor-not-allowed"
              >
                Coming Soon
              </button>
            ) : (
              <button
                className="w-full px-4 py-2 text-xs font-semibold text-white
                  bg-gradient-to-r from-accent to-[hsl(200,85%,55%)]
                  rounded-lg transition-all duration-300 hover:shadow-[0_4px_15px_hsla(250,90%,65%,0.3)]"
              >
                Connect
              </button>
            )}
          </div>
        ))}
      </div>

      {/* Settings */}
      <div className="animate-slide-up stagger-5">
        <h2 className="text-sm font-bold text-text-muted uppercase tracking-widest mb-4">
          Settings
        </h2>

        <div className="glass-card p-5 space-y-5">
          {/* LLM Provider */}
          <div>
            <label className="text-xs font-semibold text-text-secondary uppercase tracking-wider mb-2 block">
              AI Model Provider
            </label>
            <div className="flex gap-2">
              {[
                { value: "mock", label: "Mock (Free)", icon: "🧪" },
                { value: "openai", label: "OpenAI GPT-4o", icon: "🤖" },
                { value: "gemini", label: "Google Gemini", icon: "💎" },
              ].map((option) => (
                <button
                  key={option.value}
                  onClick={() => setLlmProvider(option.value)}
                  className={`flex-1 px-3 py-2.5 text-xs font-medium rounded-lg border transition-all duration-200
                    ${
                      llmProvider === option.value
                        ? "border-accent/40 bg-accent/10 text-accent-light"
                        : "border-border bg-transparent text-text-muted hover:text-text-secondary hover:bg-white/[0.04]"
                    }`}
                >
                  <span className="block text-base mb-1">{option.icon}</span>
                  {option.label}
                </button>
              ))}
            </div>
          </div>

          {/* Scan frequency */}
          <div>
            <label className="text-xs font-semibold text-text-secondary uppercase tracking-wider mb-2 block">
              Inbox Scan Frequency
            </label>
            <select
              value={scanFrequency}
              onChange={(e) => setScanFrequency(e.target.value)}
              id="scan-frequency"
              className="w-full px-3 py-2.5 text-sm text-text-primary bg-bg-input border border-border
                rounded-lg focus:outline-none focus:ring-2 focus:ring-accent/30 appearance-none cursor-pointer"
            >
              <option value="15">Every 15 minutes</option>
              <option value="30">Every 30 minutes</option>
              <option value="60">Every hour</option>
              <option value="120">Every 2 hours</option>
            </select>
          </div>
        </div>
      </div>

      {/* Info banner */}
      <div className="glass-card p-4 border-info/20 animate-fade-in">
        <div className="flex items-start gap-3">
          <span className="text-lg">ℹ️</span>
          <div>
            <p className="text-sm font-medium text-info mb-1">Using Mock Data</p>
            <p className="text-xs text-text-muted leading-relaxed">
              This MVP is running with mock Gmail and Calendar adapters. When you&apos;re ready to go live,
              configure your Google Cloud credentials and switch the adapters in the backend.
              See the README for setup instructions.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}

function StatusIndicator({ status }: { status: Integration["status"] }) {
  if (status === "connected") {
    return (
      <span className="flex items-center gap-1.5 text-[10px] font-medium text-success">
        <span className="w-1.5 h-1.5 rounded-full bg-success animate-breathe" />
        Connected
      </span>
    );
  }
  if (status === "coming_soon") {
    return (
      <span className="text-[10px] font-medium text-text-muted">Coming Soon</span>
    );
  }
  return (
    <span className="flex items-center gap-1.5 text-[10px] font-medium text-text-muted">
      <span className="w-1.5 h-1.5 rounded-full bg-text-muted" />
      Disconnected
    </span>
  );
}
