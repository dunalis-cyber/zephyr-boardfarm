import { type FormEvent, useState } from "react";

import { Button } from "./Button.tsx";
import styles from "./TextForm.module.css";

interface TextFormProps {
  /** What is typed, for screen readers. */
  label: string;
  initial?: string;
  placeholder?: string;
  required?: boolean;
  busy?: boolean;
  /** Receives the text without spaces around. */
  onSubmit: (text: string) => void;
  /** Also called on Escape. */
  onCancel: () => void;
}

/** One line of text to save or cancel, in place of what it edits. */
export function TextForm({ label, initial = "", placeholder, required, busy, onSubmit, onCancel }: TextFormProps) {
  const [text, setText] = useState(initial);
  const submit = (event: FormEvent) => {
    event.preventDefault();
    const trimmed = text.trim();
    if (trimmed || !required) onSubmit(trimmed);
  };
  return (
    <form className={styles.form} onSubmit={submit} onKeyDown={(event) => event.key === "Escape" && onCancel()}>
      <input
        aria-label={label}
        placeholder={placeholder}
        value={text}
        autoFocus
        required={required}
        maxLength={64}
        onChange={(event) => setText(event.target.value)}
      />
      <Button type="submit" variant="primary" disabled={busy}>
        Save
      </Button>
      <Button onClick={onCancel}>Cancel</Button>
    </form>
  );
}
