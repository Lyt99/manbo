import { useState, useEffect, useCallback } from "react";
import { getGraph } from "../api/graph";
import type { GraphData } from "../types";

interface UseGraphResult {
  graph: GraphData | null;
  loading: boolean;
  error: string | null;
  ownerFilter: string;
  setOwnerFilter: (id: string) => void;
  refetch: () => void;
}

export function useGraph(): UseGraphResult {
  const [graph, setGraph] = useState<GraphData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [ownerFilter, setOwnerFilter] = useState("");
  const [tick, setTick] = useState(0);

  useEffect(() => {
    setLoading(true);
    setError(null);
    getGraph({ owner_id: ownerFilter || undefined })
      .then(setGraph)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [ownerFilter, tick]);

  const refetch = useCallback(() => setTick((t) => t + 1), []);

  return { graph, loading, error, ownerFilter, setOwnerFilter, refetch };
}
