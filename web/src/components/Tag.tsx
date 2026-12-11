import { IconButton } from "./Button.tsx";
import styles from "./Tag.module.css";

interface TagProps {
  text: string;
  /** Makes the text clickable. */
  onEdit?: () => void;
  /** Adds a remove button. */
  onRemove?: () => void;
  disabled?: boolean;
}

/** A label, read-only unless given something to do. */
export function Tag({ text, onEdit, onRemove, disabled }: TagProps) {
  return (
    <span className={styles.tag}>
      {onEdit ? (
        <button
          type="button"
          className={styles.text}
          aria-label={`Change tag ${text}`}
          disabled={disabled}
          onClick={onEdit}
        >
          {text}
        </button>
      ) : (
        <span className={styles.text}>{text}</span>
      )}
      {onRemove && <IconButton icon="cross" label={`Remove tag ${text}`} disabled={disabled} onClick={onRemove} />}
    </span>
  );
}
