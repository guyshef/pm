import type { BoardData } from "@/lib/kanban";
import type { ChatMessage } from "@/components/ChatSidebar";

const BASE = process.env.NEXT_PUBLIC_API_URL ?? "";

async function req<T>(path: string, options?: RequestInit): Promise<T> {
  const r = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!r.ok) throw new Error(`API ${options?.method ?? "GET"} ${path} failed: ${r.status}`);
  if (r.status === 204) return undefined as T;
  return r.json();
}

export const fetchBoard = (): Promise<BoardData> =>
  req("/api/board");

export const updateColumn = (columnId: string, body: { title: string }) =>
  req(`/api/columns/${columnId}`, { method: "PATCH", body: JSON.stringify(body) });

export const createCard = (body: {
  id: string;
  column_id: string;
  title: string;
  details: string;
}) => req("/api/cards", { method: "POST", body: JSON.stringify(body) });

export const deleteCard = (cardId: string) =>
  req(`/api/cards/${cardId}`, { method: "DELETE" });

export const moveCard = (cardId: string, body: { column_id: string; position: number }) =>
  req(`/api/cards/${cardId}/move`, { method: "PATCH", body: JSON.stringify(body) });

export const sendChat = (message: string, history: ChatMessage[]) =>
  req<{ reply: string; board: BoardData }>("/api/chat", {
    method: "POST",
    body: JSON.stringify({ message, history }),
  });
