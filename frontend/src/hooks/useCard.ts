import { useState, useEffect, useCallback } from "react";
import { getCard } from "../api/cards";
import type { CardDetail } from "../types";

interface UseCardResult {
  card: CardDetail | null;
  loading: boolean;
  error: string | null;
  refetch: () => void;
}

export function useCard(id: string): UseCardResult {
  const [card, setCard] = useState<CardDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [tick, setTick] = useState(0);

  useEffect(() => {
    if (!id) return;
    setLoading(true);
    setError(null);
    getCard(id)
      .then(setCard)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [id, tick]);

  const refetch = useCallback(() => setTick((t) => t + 1), []);

  return { card, loading, error, refetch };
}
