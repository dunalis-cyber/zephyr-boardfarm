import { type Board, boardTitle, groupByHub, portKey, type PortStatus } from "./farm.ts";
import styles from "./HubPanel.module.css";
import { PortSocket } from "./PortSocket.tsx";

interface HubPanelProps {
  ports: PortStatus[];
  /** Boards plugged into these ports, to call them by name. */
  boards: Board[];
  /** Key of the selected port, see portKey. */
  selected: string | null;
  onSelect: (port: string) => void;
}

/** A hub drawn as it is: one socket per port, grouped by cascaded hub. */
export function HubPanel({ ports, boards, selected, onSelect }: HubPanelProps) {
  const titles = new Map(
    boards.filter((board) => board.product !== null).map((board) => [portKey(board.port), boardTitle(board)]),
  );
  return (
    <div className={styles.hub}>
      {groupByHub(ports).map(([hub, group]) => (
        <div className={styles.group} key={hub}>
          <h3 className={`${styles.name} mono`}>{hub}</h3>
          <ul className={styles.sockets}>
            {group.map((status) => {
              const key = portKey(status.port);
              return (
                <li key={key}>
                  <PortSocket
                    status={status}
                    title={titles.get(key)}
                    selected={selected === key}
                    onSelect={() => onSelect(key)}
                  />
                </li>
              );
            })}
          </ul>
        </div>
      ))}
    </div>
  );
}
