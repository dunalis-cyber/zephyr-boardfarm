import { groupByHub, portKey, type PortStatus } from "./farm.ts";

interface HubPanelProps {
  ports: PortStatus[];
  selected: string | null;
  onSelect: (port: string) => void;
}

/** The hub drawn as it is: one socket per port, filled when something is plugged in. */
export function HubPanel({ ports, selected, onSelect }: HubPanelProps) {
  return (
    <section className="hub" aria-label="Hub ports">
      {groupByHub(ports).map(([hub, group]) => (
        <div className="hub-group" key={hub}>
          <h2 className="hub-name mono">{hub}</h2>
          <ul className="sockets">
            {group.map((status) => (
              <li key={status.port.number}>
                <Socket
                  status={status}
                  selected={selected === portKey(status.port)}
                  onSelect={() => onSelect(portKey(status.port))}
                />
              </li>
            ))}
          </ul>
        </div>
      ))}
    </section>
  );
}

function Socket({ status, selected, onSelect }: { status: PortStatus; selected: boolean; onSelect: () => void }) {
  const { device, power, port } = status;
  const label = device ? device.product || `${device.vendor_id}:${device.product_id}` : power === "off" ? "Off" : "Empty";
  return (
    <button
      type="button"
      className="socket"
      data-plugged={device !== null}
      aria-pressed={selected}
      aria-label={`Port ${port.number}, power ${power}, ${label}`}
      disabled={!device?.serial}
      onClick={onSelect}
    >
      <span className="socket-head mono">
        {port.number}
        <span className="led" data-power={power} />
      </span>
      <span className="slot" aria-hidden="true">
        <i />
        <i />
        <i />
        <i />
      </span>
      <span className="socket-label" title={label}>
        {label}
      </span>
    </button>
  );
}
