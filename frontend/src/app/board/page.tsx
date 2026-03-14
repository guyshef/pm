"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { isAuthenticated, logout } from "@/lib/auth";
import { KanbanBoard } from "@/components/KanbanBoard";

export default function BoardPage() {
  const router = useRouter();

  useEffect(() => {
    if (!isAuthenticated()) router.replace("/");
  }, [router]);

  const handleLogout = () => {
    logout();
    router.push("/");
  };

  return <KanbanBoard onLogout={handleLogout} />;
}
