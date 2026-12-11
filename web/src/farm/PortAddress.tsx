import type { Port } from "./farm.ts";
import styles from "./PortAddress.module.css";

/** Where something is plugged in, written the same way everywhere: hub / port. */
export function PortAddress({ port, highlighted = false }: { port: Port; highlighted?: boolean }) {
  return (
    <span className={`mono ${highlighted ? styles.highlighted : ""}`}>
      {port.hub} <span className={styles.slash}>/</span> {port.number}
    </span>
  );
}
