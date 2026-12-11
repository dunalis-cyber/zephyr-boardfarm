import { type ReactNode, useState } from "react";

import { useAction } from "../hooks/useAction.ts";
import { Alert } from "./Alert.tsx";
import { IconButton } from "./Button.tsx";
import styles from "./EditableText.module.css";
import { TextForm } from "./TextForm.tsx";

interface EditableTextProps {
  /** What the text is, such as "board name". */
  label: string;
  /** Current text, empty when there is none. */
  value: string;
  /** Saves the text, empty to remove it. A rejection is shown, and what was typed is kept. */
  onSave: (text: string) => Promise<void>;
  placeholder?: string;
  /** How the text is shown when it is not being edited. */
  children: ReactNode;
}

/** A text that can be changed in place. */
export function EditableText({ label, value, onSave, placeholder, children }: EditableTextProps) {
  const [editing, setEditing] = useState(false);
  const { busy, error, run, clearError } = useAction();

  const close = () => {
    setEditing(false);
    clearError();
  };
  const save = async (text: string) => {
    if (text === value || (await run(() => onSave(text)))) close();
  };

  if (!editing) {
    return (
      <div className={styles.text}>
        {children}
        <IconButton icon="pencil" label={`Edit ${label}`} onClick={() => setEditing(true)} />
      </div>
    );
  }
  return (
    <div className={styles.editing}>
      <TextForm
        label={label}
        initial={value}
        placeholder={placeholder}
        busy={busy}
        onSubmit={(text) => void save(text)}
        onCancel={close}
      />
      {error && <Alert>{error}</Alert>}
    </div>
  );
}
