"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useSidebar } from "./AppShell";

const NAV_ITEMS = [
  {
    label: "Dashboard",
    href: "/",
    icon: (
      <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
        <rect x="2" y="2" width="7" height="8" rx="2" stroke="currentColor" strokeWidth="1.5" />
        <rect x="11" y="2" width="7" height="5" rx="2" stroke="currentColor" strokeWidth="1.5" />
        <rect x="2" y="12" width="7" height="5" rx="2" stroke="currentColor" strokeWidth="1.5" />
        <rect x="11" y="9" width="7" height="8" rx="2" stroke="currentColor" strokeWidth="1.5" />
      </svg>
    ),
  },
  {
    label: "Queue",
    href: "/queue",
    icon: (
      <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
        <path d="M3 5h14M3 10h14M3 15h10" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" />
      </svg>
    ),
  },
  {
    label: "Integrations",
    href: "/integrations",
    icon: (
      <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
        <circle cx="10" cy="10" r="3" stroke="currentColor" strokeWidth="1.5" />
        <path d="M10 2v3M10 15v3M2 10h3M15 10h3M4.22 4.22l2.12 2.12M13.66 13.66l2.12 2.12M4.22 15.78l2.12-2.12M13.66 6.34l2.12-2.12" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" />
      </svg>
    ),
  },
];

export function Sidebar() {
  const pathname = usePathname();
  const { expanded, setExpanded } = useSidebar();

  return (
    <aside
      className={`fixed top-0 left-0 h-full z-50 flex flex-col transition-all duration-300 ease-in-out
        ${expanded ? "w-[260px]" : "w-[72px]"}
        bg-bg-secondary/80 backdrop-blur-xl border-r border-border`}
    >
      {/* Logo */}
      <div className="flex items-center gap-3 px-5 h-16 border-b border-border shrink-0">
        <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-accent to-[hsl(200,85%,55%)] flex items-center justify-center shrink-0 glow-accent">
          <svg width="18" height="18" viewBox="0 0 18 18" fill="none">
            <path d="M9 1l2.47 5.01L17 7.24l-4 3.9.94 5.5L9 14.14l-4.94 2.5.94-5.5-4-3.9 5.53-.73L9 1z" fill="white" />
          </svg>
        </div>
        {expanded && (
          <div className="animate-fade-in overflow-hidden">
            <h1 className="text-sm font-bold tracking-tight text-text-primary whitespace-nowrap">Life Saver</h1>
            <p className="text-[10px] text-text-muted font-medium tracking-wider uppercase whitespace-nowrap">AI Assistant</p>
          </div>
        )}
      </div>

      {/* Nav */}
      <nav className="flex-1 py-4 px-3 space-y-1 overflow-y-auto">
        {NAV_ITEMS.map((item) => {
          const isActive = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              id={`nav-${item.label.toLowerCase()}`}
              title={!expanded ? item.label : undefined}
              className={`flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all duration-200
                ${
                  isActive
                    ? "bg-accent/12 text-accent-light shadow-[inset_0_0_0_1px_hsla(250,80%,65%,0.2)]"
                    : "text-text-secondary hover:text-text-primary hover:bg-white/[0.04]"
                }`}
            >
              <span className={`shrink-0 transition-colors ${isActive ? "text-accent" : ""}`}>
                {item.icon}
              </span>
              {expanded && <span className="truncate">{item.label}</span>}
              {isActive && expanded && (
                <span className="ml-auto w-1.5 h-1.5 rounded-full bg-accent animate-pulse-glow shrink-0" />
              )}
            </Link>
          );
        })}
      </nav>

      {/* Collapse toggle */}
      <div className="px-3 pb-3 shrink-0">
        <button
          onClick={() => setExpanded(!expanded)}
          id="sidebar-toggle"
          title={expanded ? "Collapse sidebar" : "Expand sidebar"}
          className="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-xs text-text-muted hover:text-text-secondary hover:bg-white/[0.04] transition-all"
        >
          <svg
            width="16"
            height="16"
            viewBox="0 0 16 16"
            fill="none"
            className={`shrink-0 transition-transform duration-300 ${expanded ? "" : "rotate-180"}`}
          >
            <path d="M10 12l-4-4 4-4" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
          {expanded && <span>Collapse</span>}
        </button>
      </div>

      {/* User avatar */}
      <div className="px-3 pb-4 border-t border-border pt-4 shrink-0">
        <div className="flex items-center gap-3 px-3">
          <div className="w-8 h-8 rounded-full bg-gradient-to-br from-accent-muted to-accent/40 flex items-center justify-center shrink-0">
            <span className="text-xs font-bold text-white">V</span>
          </div>
          {expanded && (
            <div className="animate-fade-in overflow-hidden">
              <p className="text-sm font-medium text-text-primary truncate">Vikas</p>
              <p className="text-[10px] text-text-muted truncate">Solo Founder</p>
            </div>
          )}
        </div>
      </div>
    </aside>
  );
}
