import { type FormEvent, useState } from "react";

import { addTag, changeTag, removeTag } from "./api.ts";
import { type Board, portKey } from "./farm.ts";

interface BoardRowProps {
  board: Board;
  selected: boolean;
  onChange: () => Promise<void>;
}

/** A tag being typed, and the tag it replaces if any. */
interface Draft {
  text: string;
  replaces: string | null;
}

export function BoardRow({ board, selected, onChange }: BoardRowProps) {
  const [draft, setDraft] = useState<Draft | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const apply = async (change: () => Promise<unknown>) => {
    setBusy(true);
    try {
      await change();
      setDraft(null);
      setError(null);
      await onChange();
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : String(cause));
    } finally {
      setBusy(false);
    }
  };

  const edit = (next: Draft | null) => {
    setDraft(next);
    setError(null);
  };

  const save = (event: FormEvent) => {
    event.preventDefault();
    if (!draft) return;
    const { replaces } = draft;
    const text = draft.text.trim();
    void apply(() => (replaces === null ? addTag(board, text) : changeTag(board, replaces, text)));
  };

  return (
    <li className="board" data-selected={selected} data-detected={board.product !== null} id={portKey(board.port)}>
      <p className="address mono">
        {board.port.hub} <span>/</span> {board.port.number}
      </p>
      <div className="identity">
        <p className="product">{board.model ?? board.product ?? "Not detected"}</p>
        <p className="serial">
          {board.model && `${board.product} `}
          <span className="mono">{board.serial}</span>
        </p>
      </div>
      <div className="tags">
        {board.tags.map((tag) => (
          <span className="tag" key={tag}>
            <button
              type="button"
              className="tag-text"
              aria-label={`Change tag ${tag}`}
              onClick={() => edit({ text: tag, replaces: tag })}
            >
              {tag}
            </button>
            <button
              type="button"
              className="tag-remove"
              aria-label={`Remove tag ${tag}`}
              disabled={busy}
              onClick={() => void apply(() => removeTag(board, tag))}
            >
              <Icon path="M4.5 4.5l7 7M11.5 4.5l-7 7" />
            </button>
          </span>
        ))}
        {draft === null && (
          <button type="button" className="add" onClick={() => edit({ text: "", replaces: null })}>
            <Icon path="M8 3.5v9M3.5 8h9" />
            Add tag
          </button>
        )}
        {draft && (
          <form className="tag-form" onSubmit={save} onKeyDown={(event) => event.key === "Escape" && edit(null)}>
            <input
              aria-label="Tag"
              placeholder="STSAFE-A120"
              value={draft.text}
              autoFocus
              required
              maxLength={64}
              onChange={(event) => setDraft({ ...draft, text: event.target.value })}
            />
            <button type="submit" className="primary" disabled={busy}>
              Save
            </button>
            <button type="button" className="quiet" onClick={() => edit(null)}>
              Cancel
            </button>
          </form>
        )}
        {error && (
          <p className="row-error" role="alert">
            {error}
          </p>
        )}
      </div>
    </li>
  );
}

function Icon({ path }: { path: string }) {
  return (
    <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" aria-hidden="true">
      <path d={path} strokeLinecap="round" />
    </svg>
  );
}
