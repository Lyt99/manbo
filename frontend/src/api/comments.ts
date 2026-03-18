import { api } from "./client";
import type { CommentItem } from "../types";

export function addComment(cardId: string, data: { body: string }) {
  return api.post<CommentItem>(`/cards/${cardId}/comments`, data);
}

export function deleteComment(cardId: string, commentId: string) {
  return api.delete(`/cards/${cardId}/comments/${commentId}`);
}
