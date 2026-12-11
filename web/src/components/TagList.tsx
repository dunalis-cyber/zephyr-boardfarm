import { type FormEvent, useState } from "react";

import { useAction } from "../hooks/useAction.ts";
import { Alert } from "./Alert.tsx";
import { Button } from "./Button.tsx";
import { Tag } from "./Tag.tsx";
import styles from "./TagList.module.css";

interface TagListProps {
  tags: string[];
  /** Each of these saves the change. A rejection is shown, and what was typed is kept. */
  onAdd: (tag: string) => Promise<void>;
  onChange: (from: string, to: string) => Promise<void>;
  onRemove: (tag: string) => Promise<void>;
  placeholder?: string;
}

/** A tag being typed, and the tag it replaces if any. */
interface Draft {
  text: string;
  replaces: string | null;
}

/** Tags that can be added, changed and removed in place. */
export function TagList({ tags, onAdd, onChange, onRemove, placeholder }: TagListProps) {
  const [draft, setDraft] = useState<Draft | null>(null);
  const { busy, error, run, clearError } = useAction();

  const edit = (next: Draft | null) => {
    setDraft(next);
    clearError();
  };

  const save = async (event: FormEvent) => {
    event.preventDefault();
    if (!draft) return;
    const text = draft.text.trim();
    const { replaces } = draft;
    if (await run(() => (replaces === null ? onAdd(text) : onChange(replaces, text)))) setDraft(null);
  };

  return (
    <div className={styles.list}>
      {tags.map((tag) => (
        <Tag
          key={tag}
          text={tag}
          disabled={busy}
          onEdit={() => edit({ text: tag, replaces: tag })}
          onRemove={() => void run(() => onRemove(tag))}
        />
      ))}
      {draft ? (
        <form
          className={styles.form}
          onSubmit={(event) => void save(event)}
          onKeyDown={(event) => event.key === "Escape" && edit(null)}
        >
          <input
            aria-label="Tag"
            placeholder={placeholder}
            value={draft.text}
            autoFocus
            required
            maxLength={64}
            onChange={(event) => setDraft({ ...draft, text: event.target.value })}
          />
          <Button type="submit" variant="primary" disabled={busy}>
            Save
          </Button>
          <Button onClick={() => edit(null)}>Cancel</Button>
        </form>
      ) : (
        <Button icon="plus" onClick={() => edit({ text: "", replaces: null })}>
          Add tag
        </Button>
      )}
      {error && <Alert>{error}</Alert>}
    </div>
  );
}
