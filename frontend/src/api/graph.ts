import { api } from "./client";
import type { GraphData } from "../types";

export function getGraph(params?: { owner_id?: string }) {
  const query = params?.owner_id ? `?owner_id=${params.owner_id}` : "";
  return api.get<GraphData>(`/graph${query}`);
}
