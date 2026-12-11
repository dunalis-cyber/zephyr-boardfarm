import { type ReactNode, useId } from "react";

import styles from "./Section.module.css";

interface SectionProps {
  title: string;
  /** Short text next to the title. */
  detail?: ReactNode;
  children: ReactNode;
}

/** A titled part of a page. */
export function Section({ title, detail, children }: SectionProps) {
  const id = useId();
  return (
    <section className={styles.section} aria-labelledby={id}>
      <header className={styles.header}>
        <h2 id={id}>{title}</h2>
        {detail && <p>{detail}</p>}
      </header>
      {children}
    </section>
  );
}
