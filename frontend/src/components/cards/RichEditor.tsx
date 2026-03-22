import { useEditor, EditorContent } from "@tiptap/react";
import StarterKit from "@tiptap/starter-kit";
import Placeholder from "@tiptap/extension-placeholder";
import { Markdown } from "tiptap-markdown";
import { useEffect } from "react";

interface Props {
  value: string;
  onChange: (markdown: string) => void;
  placeholder?: string;
}

const TOOLBAR_BTN =
  "px-2 py-1 text-sm rounded hover:bg-gray-200 transition-colors disabled:opacity-40";
const ACTIVE_BTN = "bg-gray-200 font-semibold";

export default function RichEditor({ value, onChange, placeholder }: Props) {
  const editor = useEditor({
    extensions: [
      StarterKit,
      Markdown,
      Placeholder.configure({ placeholder: placeholder ?? "Write something…" }),
    ],
    content: value,
    onUpdate({ editor }) {
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      onChange((editor.storage as any).markdown.getMarkdown());
    },
  });

  // Sync external value changes (e.g. when loading existing card)
  useEffect(() => {
    if (!editor) return;
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    const current = (editor.storage as any).markdown.getMarkdown();
    if (current !== value) {
      editor.commands.setContent(value, { emitUpdate: false });
    }
  }, [value, editor]);

  if (!editor) return null;

  return (
    <div className="border border-gray-200 rounded-lg overflow-hidden">
      {/* Toolbar */}
      <div className="flex flex-wrap gap-1 px-2 py-1.5 border-b border-gray-200 bg-gray-50">
        <button
          type="button"
          onClick={() => editor.chain().focus().toggleBold().run()}
          className={`${TOOLBAR_BTN} ${editor.isActive("bold") ? ACTIVE_BTN : ""}`}
          title="Bold"
        >
          B
        </button>
        <button
          type="button"
          onClick={() => editor.chain().focus().toggleItalic().run()}
          className={`${TOOLBAR_BTN} italic ${editor.isActive("italic") ? ACTIVE_BTN : ""}`}
          title="Italic"
        >
          I
        </button>
        <button
          type="button"
          onClick={() => editor.chain().focus().toggleStrike().run()}
          className={`${TOOLBAR_BTN} line-through ${editor.isActive("strike") ? ACTIVE_BTN : ""}`}
          title="Strikethrough"
        >
          S
        </button>
        <button
          type="button"
          onClick={() => editor.chain().focus().toggleCode().run()}
          className={`${TOOLBAR_BTN} font-mono ${editor.isActive("code") ? ACTIVE_BTN : ""}`}
          title="Inline code"
        >
          {"<>"}
        </button>

        <span className="w-px bg-gray-300 mx-1 self-stretch" />

        <button
          type="button"
          onClick={() => editor.chain().focus().toggleHeading({ level: 1 }).run()}
          className={`${TOOLBAR_BTN} ${editor.isActive("heading", { level: 1 }) ? ACTIVE_BTN : ""}`}
          title="Heading 1"
        >
          H1
        </button>
        <button
          type="button"
          onClick={() => editor.chain().focus().toggleHeading({ level: 2 }).run()}
          className={`${TOOLBAR_BTN} ${editor.isActive("heading", { level: 2 }) ? ACTIVE_BTN : ""}`}
          title="Heading 2"
        >
          H2
        </button>
        <button
          type="button"
          onClick={() => editor.chain().focus().toggleHeading({ level: 3 }).run()}
          className={`${TOOLBAR_BTN} ${editor.isActive("heading", { level: 3 }) ? ACTIVE_BTN : ""}`}
          title="Heading 3"
        >
          H3
        </button>

        <span className="w-px bg-gray-300 mx-1 self-stretch" />

        <button
          type="button"
          onClick={() => editor.chain().focus().toggleBulletList().run()}
          className={`${TOOLBAR_BTN} ${editor.isActive("bulletList") ? ACTIVE_BTN : ""}`}
          title="Bullet list"
        >
          • List
        </button>
        <button
          type="button"
          onClick={() => editor.chain().focus().toggleOrderedList().run()}
          className={`${TOOLBAR_BTN} ${editor.isActive("orderedList") ? ACTIVE_BTN : ""}`}
          title="Ordered list"
        >
          1. List
        </button>
        <button
          type="button"
          onClick={() => editor.chain().focus().toggleBlockquote().run()}
          className={`${TOOLBAR_BTN} ${editor.isActive("blockquote") ? ACTIVE_BTN : ""}`}
          title="Blockquote"
        >
          "
        </button>
        <button
          type="button"
          onClick={() => editor.chain().focus().toggleCodeBlock().run()}
          className={`${TOOLBAR_BTN} font-mono ${editor.isActive("codeBlock") ? ACTIVE_BTN : ""}`}
          title="Code block"
        >
          {"{ }"}
        </button>

        <span className="w-px bg-gray-300 mx-1 self-stretch" />

        <button
          type="button"
          onClick={() => editor.chain().focus().undo().run()}
          disabled={!editor.can().undo()}
          className={TOOLBAR_BTN}
          title="Undo"
        >
          ↩
        </button>
        <button
          type="button"
          onClick={() => editor.chain().focus().redo().run()}
          disabled={!editor.can().redo()}
          className={TOOLBAR_BTN}
          title="Redo"
        >
          ↪
        </button>
      </div>

      {/* Editor area — clicking anywhere in the padded area focuses the editor */}
      <div
        className="min-h-[300px] cursor-text"
        onClick={() => editor.chain().focus().run()}
      >
        <EditorContent
          editor={editor}
          className="prose prose-sm max-w-none p-4 focus-within:outline-none"
        />
      </div>
    </div>
  );
}
