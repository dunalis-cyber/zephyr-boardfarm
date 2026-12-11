import type { ReactNode } from "react";

import styles from "./Alert.module.css";

/** An error, announced to screen readers. Boxed when it concerns the whole page. */
export function Alert({ boxed = false, children }: { boxed?: boolean; children: ReactNode }) {
  return (
    <p className={`${styles.alert} ${boxed ? styles.boxed : ""}`} role="alert">
      {children}
    </p>
  );
}
