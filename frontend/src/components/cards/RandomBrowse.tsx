import { useCallback, useEffect, useState } from "react";
import { getRandomCards } from "../../api/cards";
import CardItem from "./CardItem";
import type { CardSummary } from "../../types";

export default function RandomBrowse() {
  const [cards, setCards] = useState<CardSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetch = useCallback(() => {
    setLoading(true);
    setError(null);
    getRandomCards(5)
      .then(setCards)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    fetch();
  }, [fetch]);

  return (
    <div className="max-w-2xl mx-auto">
      <div className="flex items-center justify-between mb-4">
        <h1 className="text-xl font-bold text-gray-800">Random Browse</h1>
        <button
          onClick={fetch}
          disabled={loading}
          className="px-4 py-2 border border-gray-200 text-gray-600 text-sm font-medium rounded-lg hover:bg-gray-50 transition-colors disabled:opacity-50"
        >
          🎲 Shuffle
        </button>
      </div>

      {error && <p className="text-red-500 text-sm mb-4">{error}</p>}

      {loading ? (
        <p className="text-center text-gray-400 py-12">Loading…</p>
      ) : cards.length === 0 ? (
        <div className="text-center py-16 text-gray-400">
          <p className="text-4xl mb-3">🎲</p>
          <p className="font-medium text-gray-600 mb-1">No cards yet</p>
          <p className="text-sm">Create some cards to start random browsing.</p>
        </div>
      ) : (
        <ul className="space-y-2">
          {cards.map((card) => (
            <li key={card.id}>
              <CardItem card={card} />
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
