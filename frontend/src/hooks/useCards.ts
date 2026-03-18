import { useState, useEffect, useCallback } from "react";
import { listCards } from "../api/cards";
import type { CardSummary } from "../types";

interface UseCardsResult {
  cards: CardSummary[];
  loading: boolean;
  error: string | null;
  search: string;
  setSearch: (q: string) => void;
  ownerFilter: string;
  setOwnerFilter: (id: string) => void;
  refetch: () => void;
}

export function useCards(): UseCardsResult {
  const [cards, setCards] = useState<CardSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [search, setSearch] = useState("");
  const [ownerFilter, setOwnerFilter] = useState("");
  const [tick, setTick] = useState(0);

  useEffect(() => {
    setLoading(true);
    setError(null);
    listCards({ owner_id: ownerFilter || undefined, q: search || undefined })
      .then(setCards)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [search, ownerFilter, tick]);

  const refetch = useCallback(() => setTick((t) => t + 1), []);

  return { cards, loading, error, search, setSearch, ownerFilter, setOwnerFilter, refetch };
}
