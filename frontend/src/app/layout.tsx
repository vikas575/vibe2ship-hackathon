import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { AppShell } from "@/components/AppShell";

const inter = Inter({
  variable: "--font-inter",
  subsets: ["latin"],
  display: "swap",
});

export const metadata: Metadata = {
  title: "Life Saver — AI Productivity Assistant",
  description:
    "Your AI executive assistant that auto-schedules tasks and pre-executes the first 20% of your work.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={`${inter.variable} h-full antialiased`}>
      <body className="min-h-full bg-bg-primary text-text-primary font-[family-name:var(--font-inter)]">
        <AppShell>{children}</AppShell>
      </body>
    </html>
  );
}
