import { useState } from "react";

import { BoardRow } from "./BoardRow.tsx";
import { boardKey, portKey } from "./farm.ts";
import { HubPanel } from "./HubPanel.tsx";
import { useFarm } from "./useFarm.ts";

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
      <header className="topbar">
        <span className="wordmark">boardfarm</span>
        <span className="live" data-ok={error === null}>
          {error === null ? "Live" : "Not up to date"}
        </span>
      </header>
      <main>
        {error && (
          <p className="banner" role="alert">
            {farm ? "Showing the last known state: " : "Nothing to show: "}
            {error}
          </p>
        )}
        {farm && (
          <>
            <div className="heading">
              <h1>USB hub</h1>
              <p>
                {used} of {farm.ports.length} ports in use
              </p>
            </div>
            <HubPanel ports={farm.ports} selected={selected} onSelect={select} />
            <div className="heading">
              <h1>Boards</h1>
              <p>Tags stay with a board on its port</p>
            </div>
            {farm.boards.length === 0 ? (
              <p className="empty">No board detected. Plug a debug probe into the hub, it shows up here by itself</p>
            ) : (
              <ul className="boards">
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
          </>
        )}
      </main>
    </>
  );
}
