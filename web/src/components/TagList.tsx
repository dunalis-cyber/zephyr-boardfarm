import { useState } from "react";

import { useAction } from "../hooks/useAction.ts";
import { Alert } from "./Alert.tsx";
import { Button } from "./Button.tsx";
import { Tag } from "./Tag.tsx";
import styles from "./TagList.module.css";
import { TextForm } from "./TextForm.tsx";

interface TagListProps {
  tags: string[];
  /** Each of these saves the change. A rejection is shown, and what was typed is kept. */
  onAdd: (tag: string) => Promise<void>;
  onChange: (from: string, to: string) => Promise<void>;
  onRemove: (tag: string) => Promise<void>;
  placeholder?: string;
}

/** What the form is open for: a new tag, or the tag it replaces. */
type Editing = { replaces: string | null };

/** Tags that can be added, changed and removed in place. */
export function TagList({ tags, onAdd, onChange, onRemove, placeholder }: TagListProps) {
  const [editing, setEditing] = useState<Editing | null>(null);
  const { busy, error, run, clearError } = useAction();

  const edit = (next: Editing | null) => {
    setEditing(next);
    clearError();
  };

  const save = async (text: string, { replaces }: Editing) => {
    if (await run(() => (replaces === null ? onAdd(text) : onChange(replaces, text)))) setEditing(null);
  };

  return (
    <div className={styles.list}>
      {tags.map((tag) => (
        <Tag
          key={tag}
          text={tag}
          disabled={busy}
          onEdit={() => edit({ replaces: tag })}
          onRemove={() => void run(() => onRemove(tag))}
        />
      ))}
      {editing ? (
        <TextForm
          key={editing.replaces}
          label="Tag"
          initial={editing.replaces ?? ""}
          placeholder={placeholder}
          required
          busy={busy}
          onSubmit={(text) => void save(text, editing)}
          onCancel={() => edit(null)}
        />
      ) : (
        <Button icon="plus" onClick={() => edit({ replaces: null })}>
          Add tag
        </Button>
      )}
      {error && <Alert>{error}</Alert>}
    </div>
  );
}
