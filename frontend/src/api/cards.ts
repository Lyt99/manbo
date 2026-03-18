import { api } from "./client";
import type { CardSummary, CardDetail } from "../types";

export interface CardCreateData {
  title: string;
  body?: string;
}

export interface CardUpdateData {
  title?: string;
  body?: string;
}

export function listCards(params?: { owner_id?: string; q?: string }) {
  const query = new URLSearchParams();
  if (params?.owner_id) query.set("owner_id", params.owner_id);
  if (params?.q) query.set("q", params.q);
  const qs = query.toString();
  return api.get<CardSummary[]>(`/cards${qs ? `?${qs}` : ""}`);
}

export function getCard(id: string) {
  return api.get<CardDetail>(`/cards/${id}`);
}

export function createCard(data: CardCreateData) {
  return api.post<CardSummary>("/cards", data);
}

export function updateCard(id: string, data: CardUpdateData) {
  return api.put<CardSummary>(`/cards/${id}`, data);
}

export function deleteCard(id: string) {
  return api.delete(`/cards/${id}`);
}

export function getRandomCards(count = 5) {
  return api.get<CardSummary[]>(`/cards/random?count=${count}`);
}
