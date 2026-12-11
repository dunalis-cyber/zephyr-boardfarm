import { useState } from "react";

import styles from "./App.module.css";
import { Alert } from "./components/Alert.tsx";
import { Section } from "./components/Section.tsx";
import { StatusDot } from "./components/StatusDot.tsx";
import { BoardRow } from "./farm/BoardRow.tsx";
import { boardKey, portKey } from "./farm/farm.ts";
import { HubPanel } from "./farm/HubPanel.tsx";
import { useFarm } from "./farm/useFarm.ts";

export function App() {
  const { farm, error, reload } = useFarm();
  const [selected, setSelected] = useState<string | null>(null);

  const select = (port: string) => {
    setSelected(port === selected ? null : port);
    document.getElementById(port)?.scrollIntoView({ block: "nearest" });
  };

  const used = farm?.ports.filter((status) => status.device !== null).length ?? 0;

  return (
    <>
      <header className={styles.topbar}>
        <h1>boardfarm</h1>
        <p>
          <StatusDot tone={error === null ? "ok" : "error"} />
          {error === null ? "Live" : "Not up to date"}
        </p>
      </header>
      <main className={styles.main}>
        {error && (
          <Alert boxed>
            {farm ? "Showing the last known state: " : "Nothing to show: "}
            {error}
          </Alert>
        )}
        {farm && (
          <>
            <Section title="USB hub" detail={`${used} of ${farm.ports.length} ports in use`}>
              <HubPanel ports={farm.ports} boards={farm.boards} selected={selected} onSelect={select} />
            </Section>
            <Section title="Boards" detail="Tags stay with a board on its port">
              {farm.boards.length === 0 ? (
                <p>No board detected. Plug a debug probe into the hub, it shows up here by itself</p>
              ) : (
                <ul className={styles.boards}>
                  {farm.boards.map((board) => (
                    <BoardRow
                      key={boardKey(board)}
                      board={board}
                      selected={selected === portKey(board.port)}
                      onChange={reload}
                    />
                  ))}
                </ul>
              )}
            </Section>
          </>
        )}
      </main>
    </>
  );
}
