import styles from "./StatusDot.module.css";

/** A small light. Decorative: say the state in text or in a label next to it. */
export function StatusDot({ tone }: { tone: "ok" | "off" | "error" }) {
  return <span className={`${styles.dot} ${styles[tone]}`} aria-hidden="true" />;
}
