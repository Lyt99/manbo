import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { useEditor, EditorContent } from "@tiptap/react";
import StarterKit from "@tiptap/starter-kit";
import { Markdown } from "tiptap-markdown";
import { deleteCard } from "../../api/cards";
import { deleteLink } from "../../api/links";
import { addComment, deleteComment } from "../../api/comments";
import { useCard } from "../../hooks/useCard";
import { useCurrentUser } from "../../hooks/useCurrentUser";
import LinkPicker from "../links/LinkPicker";

function CardBodyViewer({ body }: { body: string }) {
  const editor = useEditor({
    extensions: [StarterKit, Markdown],
    content: body,
    editable: false,
  });
  if (!editor) return null;
  return (
    <EditorContent
      editor={editor}
      className="prose prose-sm max-w-none"
    />
  );
}

export default function CardDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const currentUser = useCurrentUser();
  const { card, loading, error, refetch } = useCard(id ?? "");
  const [showLinkPicker, setShowLinkPicker] = useState(false);
  const [commentBody, setCommentBody] = useState("");
  const [commentError, setCommentError] = useState<string | null>(null);
  const [submittingComment, setSubmittingComment] = useState(false);
  const [deletingCard, setDeletingCard] = useState(false);

  async function handleDeleteCard() {
    if (!card || !id) return;
    if (!confirm(`Delete "${card.title}"? This cannot be undone.`)) return;
    setDeletingCard(true);
    try {
      await deleteCard(id);
      navigate("/cards");
    } catch (e: unknown) {
      alert(e instanceof Error ? e.message : "Delete failed");
      setDeletingCard(false);
    }
  }

  async function handleRemoveLink(linkId: string) {
    await deleteLink(linkId);
    refetch();
  }

  async function handleAddComment() {
    if (!id || !commentBody.trim()) return;
    setSubmittingComment(true);
    setCommentError(null);
    try {
      await addComment(id, { body: commentBody });
      setCommentBody("");
      refetch();
    } catch (e: unknown) {
      setCommentError(e instanceof Error ? e.message : "Failed to add comment");
    } finally {
      setSubmittingComment(false);
    }
  }

  async function handleDeleteComment(commentId: string) {
    if (!id) return;
    await deleteComment(id, commentId);
    refetch();
  }

  if (loading) return <p className="text-center text-gray-400 py-12">Loading…</p>;
  if (error) return <p className="text-center text-red-500 py-12">{error}</p>;
  if (!card) return <p className="text-center text-gray-400 py-12">Card not found.</p>;

  const isOwner = currentUser?.id === card.owner_id;

  return (
    <div className="max-w-2xl mx-auto">
      {/* Header */}
      <div className="flex items-start justify-between gap-4 mb-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-800">{card.title}</h1>
          <p className="text-sm text-gray-400 mt-1">
            by {card.owner_display_name} ·{" "}
            {new Date(card.updated_at).toLocaleDateString(undefined, {
              year: "numeric",
              month: "short",
              day: "numeric",
            })}
          </p>
        </div>
        {isOwner && (
          <div className="flex gap-2 shrink-0">
            <Link
              to={`/cards/${card.id}/edit`}
              className="px-3 py-1.5 text-sm border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
            >
              Edit
            </Link>
            <button
              onClick={handleDeleteCard}
              disabled={deletingCard}
              className="px-3 py-1.5 text-sm border border-red-200 text-red-600 rounded-lg hover:bg-red-50 transition-colors disabled:opacity-50"
            >
              Delete
            </button>
          </div>
        )}
      </div>

      {/* Body */}
      <div className="bg-white rounded-xl border border-gray-200 p-5 mb-6">
        {card.body ? (
          <CardBodyViewer body={card.body} />
        ) : (
          <p className="text-gray-400 italic text-sm">No content.</p>
        )}
      </div>

      {/* Links */}
      <section className="mb-6">
        <div className="flex items-center justify-between mb-2">
          <h2 className="text-sm font-semibold text-gray-600 uppercase tracking-wide">
            Linked Cards ({card.links.length})
          </h2>
          <button
            onClick={() => setShowLinkPicker(true)}
            className="text-xs text-blue-600 hover:underline"
          >
            + Link card
          </button>
        </div>
        {card.links.length === 0 ? (
          <p className="text-sm text-gray-400">No links yet.</p>
        ) : (
          <>
            <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-1">Outbound</h3>
            <ul className="space-y-1.5 mb-3">
              {card.links.filter((lnk) => lnk.direction === "outbound").map((lnk) => (
                <li
                  key={`${lnk.link_id}-out`}
                  className="flex items-center justify-between gap-2 px-3 py-2 bg-white border border-gray-200 rounded-lg"
                >
                  <Link
                    to={`/cards/${lnk.linked_card_id}`}
                    className="text-sm text-blue-700 hover:underline font-medium"
                  >
                    {lnk.linked_card_title}
                  </Link>
                  <span className="text-xs text-gray-400">{lnk.linked_card_owner_display_name}</span>
                  {currentUser?.id === lnk.creator_id && (
                    <button
                      onClick={() => handleRemoveLink(lnk.link_id)}
                      className="text-xs text-red-400 hover:text-red-600 shrink-0"
                    >
                      Remove
                    </button>
                  )}
                </li>
              ))}
            </ul>
            <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-1">Inbound</h3>
            <ul className="space-y-1.5">
              {card.links.filter((lnk) => lnk.direction === "inbound").map((lnk) => (
                <li
                  key={`${lnk.link_id}-in`}
                  className="flex items-center justify-between gap-2 px-3 py-2 bg-white border border-gray-200 rounded-lg"
                >
                  <Link
                    to={`/cards/${lnk.linked_card_id}`}
                    className="text-sm text-blue-700 hover:underline font-medium"
                  >
                    {lnk.linked_card_title}
                  </Link>
                  <span className="text-xs text-gray-400">{lnk.linked_card_owner_display_name}</span>
                </li>
              ))}
            </ul>
          </>
        )}
      </section>

      {/* Comments */}
      <section>
        <h2 className="text-sm font-semibold text-gray-600 uppercase tracking-wide mb-2">
          Comments ({card.comments.length})
        </h2>
        {card.comments.length > 0 && (
          <ul className="space-y-2 mb-4">
            {card.comments.map((c) => (
              <li key={c.id} className="bg-white border border-gray-200 rounded-lg px-4 py-3">
                <div className="flex items-center justify-between gap-2 mb-1">
                  <span className="text-xs font-medium text-gray-700">{c.author_display_name}</span>
                  <div className="flex items-center gap-2">
                    <span className="text-xs text-gray-400">
                      {new Date(c.created_at).toLocaleDateString()}
                    </span>
                    {currentUser?.id === c.author_id && (
                      <button
                        onClick={() => handleDeleteComment(c.id)}
                        className="text-xs text-red-400 hover:text-red-600"
                      >
                        Delete
                      </button>
                    )}
                  </div>
                </div>
                <p className="text-sm text-gray-700 whitespace-pre-wrap">{c.body}</p>
              </li>
            ))}
          </ul>
        )}
        {/* Add comment form */}
        <div className="flex gap-2">
          <textarea
            value={commentBody}
            onChange={(e) => setCommentBody(e.target.value)}
            placeholder="Add a comment…"
            rows={2}
            className="flex-1 px-3 py-2 border border-gray-200 rounded-lg text-sm resize-none focus:outline-none focus:border-blue-400"
          />
          <button
            onClick={handleAddComment}
            disabled={submittingComment || !commentBody.trim()}
            className="self-end px-4 py-2 bg-blue-600 text-white text-sm rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50"
          >
            Post
          </button>
        </div>
        {commentError && <p className="text-red-500 text-xs mt-1">{commentError}</p>}
      </section>

      {/* Link picker modal */}
      {showLinkPicker && (
        <LinkPicker
          currentCardId={card.id}
          onClose={() => setShowLinkPicker(false)}
          onLinked={() => {
            setShowLinkPicker(false);
            refetch();
          }}
        />
      )}
    </div>
  );
}
