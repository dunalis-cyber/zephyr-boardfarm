import { StatusDot } from "../components/StatusDot.tsx";
import type { PortStatus } from "./farm.ts";
import styles from "./PortSocket.module.css";

interface PortSocketProps {
  status: PortStatus;
  /** What to call the board plugged in. Defaults to the product name of the device. */
  title?: string;
  selected: boolean;
  onSelect: () => void;
}

/** One port of a hub. Can be selected when a board, that is a device with a serial number, is plugged in. */
export function PortSocket({ status, title, selected, onSelect }: PortSocketProps) {
  const { device, power, port } = status;
  const label = device ? title || device.product || `${device.vendor_id}:${device.product_id}` : power === "off" ? "Off" : "Empty";
  return (
    <button
      type="button"
      className={styles.socket}
      data-plugged={device !== null}
      aria-pressed={selected}
      aria-label={`Hub ${port.hub} port ${port.number}, power ${power}, ${label}`}
      disabled={!device?.serial}
      onClick={onSelect}
    >
      <span className={`${styles.head} mono`}>
        {port.number}
        <StatusDot tone={power === "on" ? "ok" : "off"} />
      </span>
      <span className={styles.slot} aria-hidden="true">
        <i />
        <i />
        <i />
        <i />
      </span>
      <span className={styles.label} title={label}>
        {label}
      </span>
    </button>
  );
}
