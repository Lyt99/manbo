import { api } from "./client";
import type { Link } from "../types";

export interface LinkCreateData {
  card_a_id: string;
  card_b_id: string;
}

export function listLinks(params?: { card_id?: string }) {
  const query = params?.card_id ? `?card_id=${params.card_id}` : "";
  return api.get<Link[]>(`/links${query}`);
}

export function createLink(data: LinkCreateData) {
  return api.post<Link>("/links", data);
}

export function deleteLink(id: string) {
  return api.delete(`/links/${id}`);
}
