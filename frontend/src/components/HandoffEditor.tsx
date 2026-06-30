"use client";

import { useState } from "react";
import type { Task } from "@/lib/types";

interface HandoffEditorProps {
  task: Task;
  onSave: (content: string) => void;
  onStatusChange: (status: "completed" | "dismissed" | "in_progress") => void;
}

export function HandoffEditor({ task, onSave, onStatusChange }: HandoffEditorProps) {
  const [content, setContent] = useState(task.pre_executed_content || "");
  const [isEditing, setIsEditing] = useState(false);
  const [isSaving, setIsSaving] = useState(false);

  const handleSave = async () => {
    setIsSaving(true);
    await onSave(content);
    setIsSaving(false);
    setIsEditing(false);
  };

  const renderMarkdown = (text: string) => {
    // Convert markdown to HTML with proper list grouping
    const lines = text.split("\n");
    const htmlLines: string[] = [];
    let inList = false;
    let listType: "ul" | "ol" | null = null;

    for (const line of lines) {
      const trimmed = line.trim();
      const isUl = /^[-*]\s/.test(trimmed);
      const isOl = /^\d+\.\s/.test(trimmed);

      if (isUl || isOl) {
        const newType = isUl ? "ul" : "ol";
        if (!inList || listType !== newType) {
          if (inList) htmlLines.push(`</${listType}>`);
          htmlLines.push(`<${newType}>`);
          listType = newType;
          inList = true;
        }
        const content = trimmed.replace(/^[-*]\s|^\d+\.\s/, "");
        htmlLines.push(`<li>${applyInline(content)}</li>`);
      } else {
        if (inList) { htmlLines.push(`</${listType}>`); inList = false; listType = null; }

        if (/^###\s/.test(trimmed)) {
          htmlLines.push(`<h3>${applyInline(trimmed.slice(4))}</h3>`);
        } else if (/^##\s/.test(trimmed)) {
          htmlLines.push(`<h2>${applyInline(trimmed.slice(3))}</h2>`);
        } else if (/^#\s/.test(trimmed)) {
          htmlLines.push(`<h1>${applyInline(trimmed.slice(2))}</h1>`);
        } else if (trimmed === "") {
          htmlLines.push("");
        } else {
          htmlLines.push(`<p>${applyInline(trimmed)}</p>`);
        }
      }
    }
    if (inList) htmlLines.push(`</${listType}>`);
    return htmlLines.join("\n");
  };

  const applyInline = (text: string) =>
    text.replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>");


  return (
    <div className="animate-scale-in">
      {/* Editor header */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-accent animate-breathe" />
          <h3 className="text-sm font-semibold text-text-secondary uppercase tracking-wider">
            AI-Prepared Work
          </h3>
        </div>
        <div className="flex items-center gap-2">
          {!isEditing ? (
            <button
              onClick={() => setIsEditing(true)}
              id="edit-content-btn"
              className="px-3 py-1.5 text-xs font-medium text-text-secondary hover:text-text-primary
                bg-white/[0.04] hover:bg-white/[0.08] rounded-lg border border-border
                transition-all duration-200"
            >
              ✏️ Edit
            </button>
          ) : (
            <button
              onClick={handleSave}
              disabled={isSaving}
              id="save-content-btn"
              className="px-3 py-1.5 text-xs font-medium text-white
                bg-accent hover:bg-accent-light rounded-lg
                transition-all duration-200 disabled:opacity-50"
            >
              {isSaving ? "Saving..." : "💾 Save"}
            </button>
          )}
        </div>
      </div>

      {/* Content area */}
      <div className="rounded-xl bg-bg-input border border-border overflow-hidden mb-4">
        {isEditing ? (
          <textarea
            value={content}
            onChange={(e) => setContent(e.target.value)}
            id="content-editor"
            className="w-full min-h-[300px] p-5 bg-transparent text-sm text-text-primary
              leading-relaxed resize-none focus:outline-none focus:ring-2 focus:ring-accent/30
              font-mono"
            placeholder="AI-generated content will appear here..."
          />
        ) : (
          <div
            className="p-5 prose-dark text-sm leading-relaxed min-h-[200px]"
            dangerouslySetInnerHTML={{
              __html: renderMarkdown(content || "No pre-executed content yet. The AI will generate it when the task approaches."),
            }}
          />
        )}
      </div>

      {/* Action buttons */}
      <div className="flex items-center gap-3">
        <button
          onClick={() => onStatusChange("in_progress")}
          id="approve-start-btn"
          className="flex-1 px-4 py-3 text-sm font-semibold text-white
            bg-gradient-to-r from-accent to-[hsl(200,85%,55%)]
            hover:from-accent-light hover:to-[hsl(200,85%,60%)]
            rounded-xl transition-all duration-300 transform hover:scale-[1.02]
            shadow-[0_4px_20px_hsla(250,90%,65%,0.3)]
            hover:shadow-[0_6px_30px_hsla(250,90%,65%,0.4)]"
        >
          ✅ Approve & Start Working
        </button>
        <button
          onClick={() => onStatusChange("dismissed")}
          id="dismiss-btn"
          className="px-4 py-3 text-sm font-medium text-text-muted hover:text-danger
            bg-white/[0.04] hover:bg-danger-bg rounded-xl border border-border
            hover:border-danger/30 transition-all duration-200"
        >
          Dismiss
        </button>
      </div>
    </div>
  );
}
