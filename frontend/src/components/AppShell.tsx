"use client";

import { useState, createContext, useContext } from "react";
import { Sidebar } from "@/components/Sidebar";
import { ToastProvider } from "@/components/Toast";

interface SidebarContextValue {
  expanded: boolean;
  setExpanded: (v: boolean) => void;
}

const SidebarContext = createContext<SidebarContextValue>({
  expanded: true,
  setExpanded: () => {},
});

export const useSidebar = () => useContext(SidebarContext);

export function AppShell({ children }: { children: React.ReactNode }) {
  const [expanded, setExpanded] = useState(true);

  return (
    <SidebarContext.Provider value={{ expanded, setExpanded }}>
      <div className="flex min-h-screen">
        <Sidebar />
        <main
          className={`flex-1 transition-all duration-300 ease-in-out relative z-10
            ${expanded ? "ml-[260px]" : "ml-[72px]"}`}
        >
          <div className="max-w-6xl mx-auto px-6 py-8">
            <ToastProvider>
              {children}
            </ToastProvider>
          </div>
        </main>
      </div>
    </SidebarContext.Provider>
  );
}
