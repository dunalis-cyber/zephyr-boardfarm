import { useEffect, useRef } from "react";

import { EditableText } from "../components/EditableText.tsx";
import { TagList } from "../components/TagList.tsx";
import { addTag, changeTag, removeTag, renameBoard } from "./api.ts";
import styles from "./BoardRow.module.css";
import { type Board, boardTitle, isDetected } from "./farm.ts";
import { PortAddress } from "./PortAddress.tsx";

interface BoardRowProps {
  board: Board;
  selected: boolean;
  /** Called once a change is saved, to reload the board. */
  onChange: () => Promise<void>;
}

/** A board in a list: where it is, what it is, and its tags. Scrolls into view when selected. */
export function BoardRow({ board, selected, onChange }: BoardRowProps) {
  const row = useRef<HTMLLIElement>(null);
  useEffect(() => {
    if (selected) row.current?.scrollIntoView({ block: "nearest" });
  }, [selected]);

  const title = boardTitle(board);
  const details = [board.model, board.product ?? "Not detected"].filter((detail) => detail && detail !== title);
  return (
    <li ref={row} className={styles.row} data-selected={selected} data-detected={isDetected(board)}>
      <PortAddress port={board.port} highlighted={selected} />
      <div>
        <EditableText
          label="board name"
          value={board.name ?? ""}
          placeholder={board.model ?? "Board name"}
          onSave={(name) => renameBoard(board, name).then(onChange)}
        >
          <p className={styles.name}>{title}</p>
        </EditableText>
        <p className={styles.probe}>
          {details.map((detail) => `${detail} `)}
          <span className="mono">{board.serial}</span>
        </p>
      </div>
      <TagList
        tags={board.tags}
        placeholder="STSAFE-A120"
        onAdd={(tag) => addTag(board, tag).then(onChange)}
        onChange={(from, to) => changeTag(board, from, to).then(onChange)}
        onRemove={(tag) => removeTag(board, tag).then(onChange)}
      />
    </li>
  );
}
