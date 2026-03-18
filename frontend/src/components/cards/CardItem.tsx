import { Link } from "react-router-dom";
import type { CardSummary } from "../../types";

interface Props {
  card: CardSummary;
}

export default function CardItem({ card }: Props) {
  const date = new Date(card.updated_at).toLocaleDateString(undefined, {
    year: "numeric",
    month: "short",
    day: "numeric",
  });

  return (
    <Link
      to={`/cards/${card.id}`}
      className="block p-4 bg-white rounded-lg border border-gray-200 hover:border-blue-300 hover:shadow-sm transition-all"
    >
      <div className="flex items-start justify-between gap-2">
        <h3 className="font-medium text-gray-800 leading-snug">{card.title}</h3>
        <span className="text-xs text-gray-400 shrink-0">{date}</span>
      </div>
      <div className="mt-1 flex items-center gap-3 text-xs text-gray-400">
        <span>{card.owner_display_name}</span>
        {card.link_count > 0 && <span>🔗 {card.link_count}</span>}
      </div>
    </Link>
  );
}
