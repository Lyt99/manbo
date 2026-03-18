import { useEffect, useRef, useState } from "react";
import { listCards } from "../../api/cards";
import { createLink } from "../../api/links";
import type { CardSummary } from "../../types";

interface Props {
  currentCardId: string;
  onClose: () => void;
  onLinked: () => void;
}

export default function LinkPicker({ currentCardId, onClose, onLinked }: Props) {
  const [allCards, setAllCards] = useState<CardSummary[]>([]);
  const [query, setQuery] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [linking, setLinking] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    listCards()
      .then((cards) => setAllCards(cards.filter((c) => c.id !== currentCardId)))
      .catch((e) => setError(e.message));
    inputRef.current?.focus();
  }, [currentCardId]);

  const filtered = allCards.filter(
    (c) =>
      c.title.toLowerCase().includes(query.toLowerCase()) ||
      c.owner_display_name.toLowerCase().includes(query.toLowerCase()),
  );

  async function handleLink(targetId: string) {
    setLinking(targetId);
    setError(null);
    try {
      await createLink({ card_a_id: currentCardId, card_b_id: targetId });
      onLinked();
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Failed to create link");
      setLinking(null);
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40">
      <div className="bg-white rounded-xl shadow-xl w-full max-w-md mx-4 overflow-hidden">
        <div className="p-4 border-b border-gray-200 flex items-center justify-between">
          <h2 className="font-semibold text-gray-800">Link to a card</h2>
          <button onClick={onClose} className="text-gray-400 hover:text-gray-600 text-lg">
            ✕
          </button>
        </div>

        <div className="p-4">
          <input
            ref={inputRef}
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search cards by title…"
            className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:border-blue-400 mb-3"
          />

          {error && <p className="text-red-500 text-sm mb-3">{error}</p>}

          <ul className="max-h-64 overflow-y-auto space-y-1">
            {filtered.length === 0 ? (
              <li className="text-sm text-gray-400 text-center py-4">No matching cards</li>
            ) : (
              filtered.map((card) => (
                <li key={card.id}>
                  <button
                    onClick={() => handleLink(card.id)}
                    disabled={linking === card.id}
                    className="w-full text-left px-3 py-2 rounded-lg hover:bg-blue-50 transition-colors disabled:opacity-50"
                  >
                    <span className="text-sm font-medium text-gray-800">{card.title}</span>
                    <span className="ml-2 text-xs text-gray-400">{card.owner_display_name}</span>
                  </button>
                </li>
              ))
            )}
          </ul>
        </div>
      </div>
    </div>
  );
}
